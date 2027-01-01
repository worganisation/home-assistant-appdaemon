# Plant watering forecast

Open `sensor.plant_watering_forecast` in Home Assistant. The state summarises checks and the attributes list individual pots. Use the [Plant moisture dashboard](https://grafana.worgarsi.de/d/plant-moisture) for the underlying history.

| Attribute | How to read it |
| --- | --- |
| `check_now` | Check the soil by hand. A low probe reading alone cannot determine whether the plant needs water. |
| `check_probes` | Inspect the probe and soil together. A zero reading can also indicate poor contact. |
| `watch_72h` | Check these pots over the next three days if drying continues. A moisture rise can interrupt that trend. |
| `plants` | Each source entity maps to its name, status, last observed moisture, reference level, sample time, 24-hour estimate, optional range and watch flag. A missing estimate means the evidence is insufficient or the pot already needs inspection. |
| `as_of`, `valid_until` | UTC decision and expiry times. Ignore the summary past its expiry, including when AppDaemon stops. |

AppDaemon reads four days of Recorder history at startup and every 30 minutes. It writes only this advisory sensor. An unsuccessful read clears the guidance. The app needs no Grafana or InfluxDB credential, notification service or pump access.

## Probe settings

The [pot list](model.py) uses stable entity IDs. Check the mapping when moving a probe. Apollo PLT-1B sensors use the HA mobile card's red band below 20%. The wet and dry voltage numbers calibrate the sensor. AOYAN probes use their own `soil_warning` number, inclusive, and `soil_calibration` offset. Treat both cutoffs as inspection prompts. Grow HAT channels need a verified pot mapping and an inspection threshold before they can join this list.

## Reading the estimate

The app ignores repeated values and uses up to 84 hours of changes. A gap over 18 hours, a rise of at least five percentage points from the recent minimum, a single drop of ten points, a zero or invalid percentage, or a change of setting starts a fresh segment. A brief unavailable state on wake adds no observation. Missing current readings or settings suppress the estimate.

Each occupied six-hour UTC interval contributes one median. At least four intervals must span 42 hours. The daily drying rate is the median of pairwise drops per day at least 18 hours apart. The lower quartile must be positive and the median at least half a percentage point per day. The projection starts at the latest interval median. `moisture_24h` is the estimated percentage one day after `sampled_at`. The three-day watch also accounts for the age of that reading.

`range_24h` uses the pot's historical 90th percentile absolute error, rounded up to whole percentage points. It is an empirical guide with no guaranteed coverage. The radius applies only at its fitted wet and dry voltages. Estimates without an error band are marked provisional. To recalibrate, replay the same forecast at the end of each occupied six-hour interval, score against the median four intervals later, and reserve a later period to measure coverage. Keep the calibration and evaluation periods separate. Treat nearby forecasts in the same drying cycle as correlated.
