"""Keep the Home Assistant configuration checks aligned with running Core."""

from __future__ import annotations

import re
from pathlib import Path
from typing import TYPE_CHECKING, Final

from appdaemon.plugins.hass.hassapi import Hass
from github import Github, InputGitAuthor
from github.Auth import Token

if TYPE_CHECKING:
    from github.Repository import Repository

REPO_NAME: Final[str] = "worganisation/home-assistant"


class VersionFileCommitter(Hass):
    """Propose the running Core version for Home Assistant's CI matrix."""

    github_author: InputGitAuthor
    repo: Repository

    def initialize(self) -> None:
        """Check the Core version on app startup and Home Assistant reconnects.

        Raises:
            OSError: The Home Assistant bot token file cannot be read.
            GithubException: The bot cannot access the configuration repository.
        """
        token_file = Path(self.args["github_token_file"])
        auth = Token(token_file.read_text(encoding="utf-8").strip())
        self.repo = Github(auth=auth).get_repo(REPO_NAME)

        self.github_author = InputGitAuthor(
            name="Home Assistant",
            email=self.args.get("github_email", ""),
        )

        self.listen_event(self.commit_version_file, "plugin_started")
        self.commit_version_file("plugin_started", {})

    def commit_version_file(
        self,
        event_type: str,
        data: dict[str, object],
        **kwargs: object,
    ) -> None:
        """Open a version PR when the running stable Core differs from main.

        Args:
            event_type: AppDaemon event name.
            data: Plugin connection details.
            **kwargs: AppDaemon callback metadata.

        Raises:
            TypeError: The repository version path is a directory.
            GithubException: GitHub rejects a repository or pull request operation.
        """
        del event_type, data, kwargs

        local_version = (self.get_plugin_config() or {}).get("version")
        if not isinstance(local_version, str) or not re.fullmatch(
            r"[0-9]{4}\.[0-9]+\.[0-9]+",
            local_version,
        ):
            self.log("Skipping version PR for Core version %s", local_version)
            return

        self.log("Running Core version: %s", local_version)

        remote_file = self.repo.get_contents(".HA_VERSION")

        if isinstance(remote_file, list):
            raise TypeError(remote_file)

        remote_version = remote_file.decoded_content.decode("utf-8").strip()

        self.log("Remote version: %s", remote_version)

        if local_version != remote_version:
            branch_name = f"chore/home-assistant-{local_version}"

            if any(branch.name == branch_name for branch in self.repo.get_branches()):
                self.log("Branch `%s` already exists", branch_name)
                return

            ref = self.repo.get_git_ref("heads/main")
            self.repo.create_git_ref(
                ref=f"refs/heads/{branch_name}",
                sha=ref.object.sha,
            )

            commit_message = f"chore(ha): check config against Core {local_version}"

            self.log("Creating commit with message: %s", commit_message)

            self.repo.update_file(
                ".HA_VERSION",
                commit_message,
                local_version + "\n",
                remote_file.sha,
                branch=branch_name,
                author=self.github_author,
                committer=self.github_author,
            )

            self.log("Creating pull request")

            pr = self.repo.create_pull(
                title=commit_message,
                body=(
                    "<details>\n<summary>Summary</summary>\n\n"
                    f"Test the configuration against Home Assistant Core {local_version}, "
                    "the installed version, alongside the latest stable release. "
                    f"The current checks target {remote_version}.\n\n</details>"
                ),
                head=branch_name,
                base="main",
                draft=False,
            )

            pr.set_labels("non-functional", "tools")

            self.log(pr.html_url)

            self.persistent_notification(
                title="Home Assistant Version Bump",
                message=f"[Update the configuration checks]({pr.html_url}) from "
                f"Core {remote_version} to the installed version, {local_version}.",
            )
