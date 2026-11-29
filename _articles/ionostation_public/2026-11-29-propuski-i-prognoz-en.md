---
title: "ionostation: Reading the Gaps in MUF and Checking Each Day’s Forecast"
project: ionostation_public
pair: ionostation-propuski-i-prognoz
platform: VK
type: Technical breakdown
date: 2026-11-29
source_from: 54afea30e55080f082f79260b794ca8d45bd6236
source_rev: dd5f7d4dc68d6209f5c1d6abb8f4c7fd592047a0
lang: en
authors:
  - Nikita Konkin
summary: "Grey points mark estimates between soundings. A daily chart compares measured frequencies with forecasts issued in advance, and the archive offers echo windows for a chosen period and sampling interval."
image: /assets/ionostation_public/forecast-days-preview.png
translation_of: 2026-11-29-propuski-i-prognoz.md
links:
  repo: "https://github.com/nikita-konkin/ionograms-handler"
  demo: "https://ionostation.volgatech-itrc.ru/"
tags: [ionosphere, chirp-sounding, muf, forecasting]
---

In the [first look at the public ionostation page]({% link _articles/ionostation_public/2026-11-16-ionostation-onlajn-en.md %}), a table scored the forecast over the full record and the most recent 24 hours. A new chart shows how the error varied from day to day on the Nicosia–Yoshkar-Ola path. The main chart now marks estimates inside gaps in the maximum observed frequency (MUF) record. The archive also offers a way to download echo windows from several hours or days of soundings at once.

## Reading the frequency between soundings

At 06:39 UTC on 22 November, the page gives a MUF of 28.8 MHz. The surrounding measurements are blue, but this point is grey. Its tooltip reads «МНЧ, восстановлено, оценка» (MUF, restored, an estimate). The ±1.0 MHz beside the frequency is one standard deviation of the model’s estimate at that instant. There is no observed trace behind the 28.8 MHz value.

{% include screen.html src="/assets/ionostation_public/restored-en.webp" wide=true width=1413 height=382 caption="The grey point at 06:39 UTC on 22 November carries a MUF estimate of 28.8 ± 1.0 MHz." alt="Maximum and lowest observed frequency chart with blue, grey and orange points; the tooltip reads ‘2026-11-22 06:39 UTC’ and ‘MUF, restored, an estimate 28.8 ±1.0 MHz’, and the legend also lists ‘MUF’, ‘MUF, at band ceiling’ and ‘LOF’" %}

A gap starts and ends with a measured MUF. The interval must exceed both 25 minutes and twice the median interval between successive MUF measurements. The median accounts for the usual spacing of the points, so a uniformly sampled record can be displayed at a coarser resolution without creating apparent gaps. With only two measurements, the calculation uses a nominal interval of 10 minutes.

For gaps of up to one hour, the estimates lie on a straight line between the two measurements. The tooltip gives the frequency alone. For gaps longer than an hour and up to 18 hours, Gaussian process regression with a fixed 24-hour periodic component uses observations from as far as two days on either side. Across a morning rise, for instance, its estimates can follow a different course from a straight line between the endpoints.

Gaps longer than 18 hours stay empty. Restoration also stops at the last measurement. A forecast may extend to its right, while estimating a past gap requires a measurement at the far end. Hollow circles retain their original meaning. They mark traces that reached the upper edge of the sweep, where the actual MUF might have been higher. The lowest observed frequency (LOF) retains its own series.

## Reading a day’s forecast error

In «Прогноз и измерения по дням» (Forecast against measurement, day by day), each column covers one UTC day. Blue points mark observations. The purple line shows what the model had predicted before each point in time. Only days covered by a forecast appear, so it is worth reading the dates below the columns. Two neighbours can be several calendar days apart.

{% include screen.html src="/assets/ionostation_public/forecast-days-en.webp" wide=true width=1413 height=431 caption="At 15:45 UTC on 23 November, the forecast exceeded the measured MUF by 1.9 MHz." alt="‘Forecast against measurement, day by day’ with dates 22.11 to 29.11, blue points and a purple line; 1.81 appears above 23.11 and a dash above 29.11, with ‘measured 12.7 · forecast 14.6 · +1.9 MHz’ below the chart" %}

At 15:45 UTC on 23 November, the measured MUF was 12.7 MHz and the forecast was 14.6 MHz. That puts the signed difference in the readout at +1.9 MHz. The 1.81 MHz above the column is a different quantity. It is the mean absolute error across the matched observations that day. An overestimate in the morning and an underestimate in the evening both contribute to it.

The comparison uses measured frequencies. Grey estimates from gaps do not enter the score. If the trace reaches the band ceiling, the readout prefixes the observation with ≥ and omits the signed difference. The 29 November column already contains a forecast curve in the capture, with a dash above it. That distinguishes a day awaiting matched observations from one with zero error. Tapping the chart opens the readout. The arrow keys step through instants.

## Choosing echo windows for a period

At publication, the archive lists just two sample days, 4 and 5 February 2026. The download example uses 5 February. Below the archive ionogram, «Скачать за период» (Download a period) takes start and end times in UTC. The selection includes the entire final minute. An end time of 23:59 therefore includes a sounding from the last few seconds of the day if its window is available.

{% include screen.html src="/assets/ionostation_public/echo-period-en.webp" wide=true width=1413 height=224 caption="A 15-minute step selects 68 echo windows for 5 February." alt="‘Download a period’ form with ‘From, UTC’ set to ‘02/05/2026 12:00 AM’, ‘to, UTC’ set to ‘02/05/2026 11:59 PM’, ‘Step’ set to ‘15 min’, a count of ‘68 windows, 108 MB’, and ‘Download ZIP’ and ‘Download the list’ buttons" %}

The choices are every sounding, 15 or 30 minutes, one hour or three hours. At a fixed step, the page takes the first available window in each interval, counting from the chosen start. A full day has 96 quarter-hour intervals, but the number of files depends on the archive. For 5 February, the page found 68 windows totalling 108 MB. Both figures appear before the download starts.

“Download ZIP” collects the selected windows in one file. “Download the list” saves their addresses, one per line, for a larger selection that may take several sessions to retrieve. If the list of soundings for any selected day fails to load, the page reports the problem and keeps both download buttons disabled. Otherwise, an incomplete selection could look just like a complete period with few observations.

## Conclusions

1. An estimate inside a gap can help a reader follow the daily cycle when its origin and the limits on restoration are visible.
2. Checking a forecast takes an issue time and an independent measurement. The readout gives the direction of the error at one instant, while the mean absolute error describes the day.
3. A period and a sampling step define where to look in an archive. A file count and size tell the reader what is actually available before a transfer starts.

## Availability

- [Public ionostation page](https://ionostation.volgatech-itrc.ru/)
- [Source code for the page](https://github.com/nikita-konkin/ionograms-handler/tree/32a0de8b2d40c5fafcaf7c855ace0c87f5d1bf11/services/publish/site)
