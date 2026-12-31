"""Sync Home Assistant's UI-managed Lovelace dashboards to GitHub."""

from __future__ import annotations

import hashlib
import re
from base64 import b64decode
from json import dumps, loads
from pathlib import Path
from typing import TYPE_CHECKING, Final

from appdaemon.plugins.hass.hassapi import Hass
from github import Github, InputGitAuthor, InputGitTreeElement
from github.Auth import Token

if TYPE_CHECKING:
    from github.Repository import Repository


def stable_int_id(value: str) -> int:
    """Return a deterministic int ID for a string notification key."""
    digest = hashlib.sha256(value.encode()).digest()[:8]
    return int.from_bytes(digest, "big") & 0x7FFFFFFFFFFFFFFF


REPO_NAME: Final[str] = "worganisation/home-assistant"


class LovelaceFileCommitter(Hass):
    """Collect dashboard snapshots in a single pull request."""

    BRANCH_NAME: Final = "chore/lovelace-ui-dashboards"
    LOVELACE_FILE_PATTERN: Final[re.Pattern[str]] = re.compile(
        r"^lovelace(_dashboards|\..+)$",
    )
    STORAGE_DIRECTORY: Final[Path] = Path("/homeassistant/.storage")
    REPO_DIRECTORY: Final[Path] = Path("lovelace/dashboards/ui_only")
    TITLE: Final = "chore(lovelace): sync UI dashboards"

    github_author: InputGitAuthor
    repo: Repository

    def initialize(self) -> None:
        """Sync dashboards on startup and listen for Home Assistant storage writes.

        Raises:
            OSError: The bot token or a dashboard file cannot be read.
            GithubException: GitHub rejects a repository or pull request operation.
        """
        token_file = Path(self.args["github_token_file"])
        auth = Token(token_file.read_text(encoding="utf-8").strip())
        self.repo = Github(auth=auth).get_repo(REPO_NAME)

        self.github_author = InputGitAuthor(
            name="Home Assistant",
            email=self.args.get("github_email", ""),
        )

        self.listen_event(self.commit_lovelace_files, "folder_watcher")
        self.commit_lovelace_files("folder_watcher", {})

    def _dashboard_changes(
        self,
        ref: str,
        filename: str | None = None,
    ) -> list[InputGitTreeElement]:
        """Compare live storage records with Git blobs, including large dashboards.

        Args:
            ref: Commit to compare against.
            filename: Changed storage filename, or None for a full startup scan.

        Returns:
            New or changed dashboard files for a single Git tree update.

        Raises:
            OSError: A storage file cannot be read.
            ValueError: A dashboard does not contain valid JSON.
            TypeError: The snapshot directory in GitHub is a file.
            GithubException: GitHub cannot read the directory or a snapshot.
        """
        entries = self.repo.get_contents(self.REPO_DIRECTORY.as_posix(), ref=ref)
        if not isinstance(entries, list):
            raise TypeError(f"Expected a directory at {self.REPO_DIRECTORY}")

        snapshots = {entry.name: entry.sha for entry in entries}
        changes: list[InputGitTreeElement] = []

        for file in self.STORAGE_DIRECTORY.iterdir():
            if filename is not None and file.name != filename:
                continue

            if not self.LOVELACE_FILE_PATTERN.fullmatch(file.name) or not file.is_file():
                continue

            dashboard = loads(file.read_text(encoding="utf-8"))
            if dashboard.get("key") != file.name:
                continue

            name = f"{file.name}.json"
            if sha := snapshots.get(name):
                blob = self.repo.get_git_blob(sha)
                if dashboard == loads(b64decode(blob.content)):
                    continue

            self.log("Syncing Lovelace file: %s", name)
            changes.append(
                InputGitTreeElement(
                    path=(self.REPO_DIRECTORY / name).as_posix(),
                    mode="100644",
                    type="blob",
                    content=dumps(dashboard, indent=2, ensure_ascii=True) + "\n",
                ),
            )

        return changes

    def commit_lovelace_files(
        self,
        event_type: str,
        data: dict[str, object],
        **kwargs: object,
    ) -> None:
        """Commit changed dashboards on startup and after storage writes or renames.

        Args:
            event_type: Home Assistant event name.
            data: Folder watcher payload, empty on startup.
            **kwargs: AppDaemon callback metadata.

        Raises:
            OSError: A dashboard file cannot be read.
            ValueError: A dashboard does not contain valid JSON.
            GithubException: GitHub rejects the sync or the branch has advanced.
        """
        del event_type, kwargs

        filename = None
        if data:
            filename = data.get("dest_file") or data.get("file")
            if not isinstance(filename, str) or not self.LOVELACE_FILE_PATTERN.fullmatch(
                filename,
            ):
                return

        branch_exists = any(b.name == self.BRANCH_NAME for b in self.repo.get_branches())
        branch = self.BRANCH_NAME if branch_exists else "main"
        ref = self.repo.get_git_ref(f"heads/{branch}")
        parent = self.repo.get_git_commit(ref.object.sha)

        if not (changes := self._dashboard_changes(parent.sha, filename)):
            self.log("Lovelace dashboard snapshots are up to date")
            return

        tree = self.repo.create_git_tree(changes, base_tree=parent.tree)
        commit = self.repo.create_git_commit(
            self.TITLE,
            tree,
            [parent],
            author=self.github_author,
            committer=self.github_author,
        )

        if branch_exists:
            ref.edit(commit.sha)
        else:
            self.repo.create_git_ref(f"refs/heads/{self.BRANCH_NAME}", commit.sha)

        self._notify_pull_request()

    def _notify_pull_request(self) -> None:
        """Open the dashboard PR if needed and link it from Home Assistant.

        Raises:
            GithubException: GitHub rejects a pull request or label operation.
        """
        pulls = self.repo.get_pulls(
            state="open",
            head=f"{self.repo.owner.login}:{self.BRANCH_NAME}",
        )
        pr = next(iter(pulls), None)
        if pr is None:
            pr = self.repo.create_pull(
                title=self.TITLE,
                body=(
                    "<details>\n<summary>Summary</summary>\n\n"
                    "Save changes made in the Home Assistant dashboard editor so "
                    "they can be reviewed and recovered from Git.\n\n</details>"
                ),
                head=self.BRANCH_NAME,
                base="main",
                draft=False,
                maintainer_can_modify=False,
            )
            pr.set_labels("chore", "ha:lovelace", "non-functional", "tools")
            action = "created"
        else:
            action = "updated"

        self.log(pr.html_url)
        self.persistent_notification(
            title="Lovelace UI Dashboard Files Updated",
            id=stable_int_id(f"lovelace_ui_dashboard_files_{action}"),
            message=f"A **[pull request]({pr.html_url})** has been {action} for the "
            "UI Lovelace dashboards.",
        )
