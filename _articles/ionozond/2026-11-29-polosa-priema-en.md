---
title: "ionozond: the HackRF One and a Receive Band Set by the Previous Sounding"
project: ionozond
pair: ionozond-polosa-priema
platform: VK
type: Technical breakdown
date: 2026-11-29
source_from: bbf2481f3af8e29f5c8d7de1df9905e6f588a1f7
source_rev: 232c6e7e7ffdebcf9c858dd56228edfc35a4adfc
lang: en
authors:
  - Nikita Konkin
summary: "The oblique sounding console now works with two receivers: the HackRF One joins the USRP N210. Either can record a chosen stretch of the transmitter sweep, and for the HackRF the program moves the receive band itself so that 2 MHz stay free above the previous sounding's echo. Temporary captures now go to memory, and the ionogram's vertical scale can be switched to kilometres."
image: /assets/ionozond/hackrf-preview.png
translation_of: 2026-11-29-polosa-priema.md
links:
  repo: "https://github.com/nikita-konkin/ionozond"
tags: [ionosphere, chirp-sounding, c++, qt, python, signal-processing]
---

The [echo-window article]({% link _articles/ionozond/2026-10-24-okno-eha-en.md %}) looked at which part of a received signal to keep in the archive. The operator can now make a choice before recording begins, too. The oblique chirp-sounding console supports two receivers, the USRP N210 and the HackRF One. Either can record a chosen stretch of the transmitter sweep, and for the HackRF the program can choose that stretch itself from the previous sounding.

## Which part of the sweep to record

At its scheduled time, the transmitter starts at a known frequency and sweeps upwards at a constant rate. The receiver sees a band around its tuning frequency. Tens of seconds can pass between the start of the sounding and the instant the signal enters that band. When both times are known, only the useful stretch needs to be recorded.

Take a transmitter that starts at 7.5 MHz, sweeps at 100 kHz/s and runs for 125 s: it finishes at 20 MHz. With a sample rate of 20 million samples per second and a receiver tuned to 23.5 MHz, the lower edge of the receiver band is 13.5 MHz. The first 6 MHz of the sweep take exactly a minute, so recording starts 60 s into the sounding and lasts for the remaining 65 s. The ionogram covers 13.5 to 20 MHz.

The schedule gains a «Начало свипа, МГц» (sweep start, MHz) row, while the tuning frequency is still entered in «Частота программного гетеродина USRP, кГц» (USRP software oscillator frequency, kHz), 23,500 in this example. A blank or zero sweep start keeps the old recording behaviour. With an explicit start, the program checks that the sweep will cross the bottom of the band. If the transmitter starts above that edge or finishes before reaching it, the station is skipped and the reason goes to the log.

The filename and header timestamp still identify the scheduled sounding, so a recording can be looked up by transmission time. The frequency span of the ionogram describes the stretch actually recorded. Such a recording can last a fractional number of seconds, and the `.lfs` header now stores the fraction, which the readers use for plots and products.

## How one sounding sets the band for the next

For the HackRF, the operator can enter `auto` as the oscillator frequency. The schedule then needs a positive sweep start and the full sweep duration. In the example below, the transmitter sweeps from 7.5 to 32 MHz in 245 s, and the 20 MHz receive band covers only part of that span.

{% include screen.html src="/assets/ionozond/schedule-auto.webp" wide=true width=1200 height=540 caption="The schedule of a test station, TEST-1, with automatic band selection." alt="The Russian schedule dialog: «Принимающая станция: TEST-1», rows for active use (ticked), a 300 s repetition period, chirptime 10 s, sweep rate 100 kHz/s, session duration 245 s, oscillator frequency auto, sweep start 7.5 MHz, latitude and longitude 45.0, FFT length 16384, ionogram cell 41 × 7.3 kHz × km, detail ×4 and ×2; below, «Замечаний нет.» (no issues)" %}

The first window starts with the sweep and spans 7.5–27.5 MHz. For the next sounding, the program finds the most recent earlier recording for the same station, looking into the previous day's folder if necessary, and reads the upper frequency of the detected echo from its `.lfp` products file. The band should leave 2 MHz above the echo. If the trace ended at 24 MHz, there are already 3.5 MHz to spare and the window stays put. If it reached 27 MHz, the upper edge moves to 29 MHz: the tuning frequency becomes 19 MHz and the lower edge 9 MHz. An echo at 31 MHz pushes the window against the end of the sweep, at 12–32 MHz, and the margin shrinks to 1 MHz.

{% include screen.html src="/assets/ionozond/band-auto-en.webp" wide=true width=1839 height=919 caption="Where the band goes for different echo tops in the previous sounding." alt="Chart ‘Receive band chosen from the previous sounding’: sweep 7.5–32 MHz, 20 MHz band. No echo: band 7.5–27.5 MHz, centre 17.5 MHz. Echo up to 24 MHz: the same band, +3.5 MHz margin. Echo up to 27 MHz: band 9–29 MHz, centre 19 MHz, +2 MHz. Echo up to 31 MHz: band 12–32 MHz, centre 22 MHz, +1 MHz at the end of the sweep" %}

The band never drops below its starting position, since its lower edge cannot go below the start of the sweep. When the echo falls, the band follows it back down. If the latest sounding has no products file or no detected echo, reception returns to the starting band: an older detection says nothing about where the echo is now. The 2 MHz margin is a station setting, and `auto` is accepted only for the HackRF; for the USRP the program rejects it.

## The receiver and its clock

The «Приёмник:» (receiver) list in the «Параметры» (Parameters) dialog selects the hardware for a console launch: the HackRF One, the USRP N210 with the host clock or with its GPS-disciplined oscillator (GPSDO), the HackRF One with time from the USRP's GPSDO, or «As configured», which takes the settings from the station file `/etc/default/ionozond`. The service, which runs without the console, still reads that file.

{% include screen.html src="/assets/ionozond/receiver-list.webp" wide=true width=900 height=366 max=900 caption="Choosing the receiver in the console parameters." alt="The Russian parameters dialog: sample rate 25000 kHz, decimation 625, 16384 FFT points; the receiver list is open with «HackRF One», «USRP N210 (host clock)», «USRP N210 (GPSDO)», «HackRF One (USRP GPSDO time)» and «As configured (/etc/default/ionozond)»; below are the colour scheme and ionogram sections with the vertical scale set to «h, km»" %}

The USRP N210 keeps its 25-million-sample-per-second mode. The HackRF One accepts up to 20 million. From there the paths merge: both receivers write the `.lfs` capture, `.lfp` products and `.h5` archive under the same rules, including the echo-window check and the retention of raw captures.

The HackRF supplies no hardware timestamps. So the program starts acquisition 2 s before the sweep enters the band and watches the temporary file grow throughout the sounding. Pairing sample counts with clock readings, it refines the estimate of when the stream began. The ionogram is drawn during reception, and if the estimate moves by more than 0.05 ms, dechirping is repeated before the products are built.

Time can come from the host clock or from the USRP's GPSDO, while the HackRF still receives the signal. When checking the pulse-per-second (PPS) latch, the program now accepts a latched time one second behind the GPSDO reading: the next second may have begun by the time the oscillator is read. If the check fails, the host clock is used.

## Temporary captures and the ionogram scale

The raw HackRF stream now goes by default to `/dev/shm`, a directory held in memory, when it is writable; otherwise to `~/captures`. Disk writeback no longer delays the next block of samples. At start-up the program deletes temporary captures and logs left by processes that have exited. The process ID is part of each filename, so files of a running process are left alone.

The «Вертикальная шкала:» (vertical scale) setting now takes effect. «t, ms» plots delay in milliseconds, and «h, km» plots the equivalent path length, about 300 km per millisecond. On an oblique path this is not a reflection height, which would also need the path geometry. Switching changes the tick labels and spacing on the current and control ionograms, including the one drawn during reception. The data stay in milliseconds.

{% include screen.html src="/assets/ionozond/vertical-scale.webp" wide=true width=900 height=244 max=900 caption="The ionogram scale in kilometres or milliseconds." alt="The Russian ionogram section of the parameters dialog: the «Вертикальная шкала:» list is open with «h, km» and «t, ms»; below are the ionogram cleaning settings (window 9 spectra, 3 rows in delay, neighbour threshold 11.0, detail ×4 and ×2) and the box for drawing the ionogram during reception" %}

The console now also builds with version 6.3 of Qwt, its plotting library, which changed how raster data report their axis intervals. Qwt 6.1 keeps the old path.

## Conclusions

1. The scheduled time and the moment the signal enters the band serve different purposes. The first ties a recording to the schedule, the second determines which part of the sweep it contains.
2. A sounding without a detected echo matters to the next band choice: it means the previous estimate is out of date.
3. Tying a sample stream to time takes two pieces of information: a clock reading and an estimate of the instant the first sample belongs to.

## Links

- Source code and the settings for both receivers (the Receivers section): [github.com/nikita-konkin/ionozond](https://github.com/nikita-konkin/ionozond#receivers)
