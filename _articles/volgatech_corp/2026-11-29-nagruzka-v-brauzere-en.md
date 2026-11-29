---
title: "Volgatech.Kollektiv: Teaching Workload in the Browser, Study Modes in the Timetable and Background Mail Checks"
project: volgatech_corp
pair: volgatech-nagruzka-v-brauzere
platform: VK
type: Technical breakdown
date: 2026-11-29
source_from: 66f67520d1b78ab4a8b00d52d0cf903dae8ee9c6
source_rev: 91396099ea8d29585c2c833aa6debc8ce253f849
lang: en
authors:
  - Nikita Konkin
summary: "Version 0.5.9 prepares monthly teaching hours in the web app and shows when Android last checked for mail in the background. Version 0.5.10 adds a timetable shortcut for loading group study modes and a direct route from the form 28 warning to its header."
image: /assets/volgatech_corp/release-preview.png
translation_of: 2026-11-29-nagruzka-v-brauzere.md
links:
  repo: "https://github.com/nikita-konkin/volgatech.corp"
  demo: "https://konkin-nikita.ru/volgatech.corp/"
tags: [programming, flutter, dart, mobile-development, webview, automation]
---

In the [previous post]({% link _articles/volgatech_corp/2026-11-21-uchebnaya-nagruzka-en.md %}), «Учебная нагрузка» (teaching workload) filled the monthly portal form from the Android app. Version 0.5.9 brings those timetable hours to the desktop browser. It also adds study modes to timetable entries and shows when Android last checked for new mail. Version 0.5.10 adds a link above the first class to load study modes from the portal. In the hourly workload report, tapping the warning about a missing signatory opens the form 28 header.

## From the timetable to the open form

On a computer, the process starts in the web app. Arrows in the teaching workload section switch months. During the first seven days of a month, the app opens the previous month, so November is already selected in early December. For the current month it counts classes through yesterday, Moscow time. Each entry shows the discipline, class type, groups and number of academic hours. The copy button stays disabled if there are no classes to count.

«Подготовить для портала» (prepare for the portal) copies the month, semester and hour entries. «Открыть портал» (open portal) opens a separate tab. The «Как добавить закладку» (how to add the bookmark) link explains how to put the bookmarklet on the browser’s bookmarks bar. In «Нагрузка на первую половину дня» (first-half-of-day workload), the teacher selects the same month, clicks «Редактировать» (edit) and runs «Заполнить из Волгатех» (fill from Volgatech).

{% include screen.html src="/assets/volgatech_corp/browser-workload.webp" wide=true width=440 height=377 max=440 caption="The bookmarklet previews six lecture hours before filling the form." alt="The «Заполнить из Волгатех» panel shows «Вставить из буфера», «Проверить часы», «Лекции · ИВТ-21 · 6 ч.», a change from 0 to 6 hours, «Итого · 6 ч.» and «Заполнить»." %}

The bookmarklet reads the clipboard. If the browser denies access, the teacher can paste the data into the panel and click «Проверить часы» (check hours). The panel checks the month and semester, matches discipline names and previews changes by field. It totals disciplines from other departments separately. Occupied cells are excluded. If a discipline appears under two degree programmes, the teacher can choose the row or skip the entry.

In the example, the empty database lectures field will receive six hours. «Заполнить» (fill) writes that value into the open form. The teacher can inspect the result on the page before clicking the portal’s own «Сохранить» (save) button. If the form changes after the preview, the panel asks for a fresh check.

## What the letters beside a group mean

A department can have several workload rows for the same discipline. One way to tell them apart is the group’s study mode. The portal uses «(о)» for full-time study, «(з)» for correspondence study and «(оз)» for a combination of attendance and independent study. Version 0.5.9 reads these labels from «Мое расписание занятий» (my class timetable) on the portal. The app keeps the last successful import separately for each profile. A failed request leaves the previous data available.

<div class="screens">
{% include screen.html src="/assets/volgatech_corp/study-forms-hint.webp" caption="The link above the first class opens the portal import." alt="«Расписание занятий» on «22 НОЯБРЯ» shows «Показать форму обучения групп (оз, з, о)? Войти на портал ›» above the 08:00 class for «ИВТ-21», the 09:45 class for «ИВТ-22» and the 11:30 class for «ИВТ-31»." %}
{% include screen.html src="/assets/volgatech_corp/study-forms.webp" caption="The timetable shows all three study-mode suffixes after import." alt="«Расписание занятий» on «21 НОЯБРЯ» with three class cards labelled «ИВТ-21 (оз)», «ИВТ-22 (з)» and «ИВТ-31 (о)»." %}
</div>

On Android, the timetable import uses study mode to suggest a workload row for a single month or a batch of months. If the semester has just one row for that discipline and class type, the app suggests it whenever it is free.

When there are several rows, study mode helps narrow the choice. For example, if all the groups in a class are correspondence students, the app suggests the only free correspondence row. If one group’s mode is unknown or several rows still match, the teacher chooses.

Version 0.5.10 adds a shortcut above the first class on the phone when the timetable has lessons but no study modes. It opens «Форма обучения групп» (group study modes), asks for a portal sign-in if needed and offers a retry if the import fails. A successful import clears the hint. Dismissing it with the cross also hides it on subsequent visits.

## When the phone last checked for mail

The «Новые письма» (new mail) settings distinguish the requested interval from the last completed check. «Проверять почту» (check mail) offers 1, 5, 10, 15 or 30 minutes, an hour or a day. The default is 15 minutes. «Последняя проверка в фоне» (last background check) advances when a check succeeds, even if the inbox is empty. A network failure leaves the time unchanged and writes a report to the phone’s error log.

<div class="screens">
{% include screen.html src="/assets/volgatech_corp/mail-interval.webp" caption="Mail settings show a requested interval of 30 minutes." alt="«Настройки» shows «Новые письма», «Проверять почту», «каждые 30 минут», «Последняя проверка в фоне: 21.11.2026, 16:02» and buttons for app launch and battery settings." %}
</div>

For intervals under 15 minutes, the app schedules successive one-off checks and keeps a periodic 15-minute job as a fallback. Android can defer checks while the phone is idle. On compatible Honor and Huawei phones, «Открыть „Запуск приложений“» (open App launch) takes the user to the system’s background activity controls. A second button opens the battery exemption request when the device supports it and the exemption is still needed.

Two changes address outgoing mail. A long Cyrillic recipient name could break across lines in the message header. The updated mail library keeps each encoded word intact. Missing message text had a separate cause. The app declared base64 encoding for the entire multipart message. It now creates the multipart container first so Exchange can read the text and attachments with the correct top-level header.

## The form 28 header and release notes

In «Почасовая нагрузка» (hourly workload), the red warning names the missing report header field. Tapping «Заполните шапку: подписывающий» (complete the header: signatory) opens the header editor. When no disciplines have been selected, «Заполнить шапку формы 28» (complete the form 28 header) also appears above «Выбрать дисциплины» (choose disciplines). Completing the required fields removes the extra button.

<div class="screens">
{% include screen.html src="/assets/volgatech_corp/form28-header.webp" caption="Both the warning and the button open the report header." alt="«Почасовая нагрузка» for «НОЯБРЬ 2026» shows «ст. преподаватель Иванов Иван Иванович», «0 занятий · 0 ч.», «Заполните шапку: подписывающий», «Заполнить шапку формы 28», «Выбрать дисциплины» and a disabled «Сформировать .docx» button." %}
{% include screen.html src="/assets/volgatech_corp/whats-new.webp" caption="The release dialog lists three changes in version 0.5.10." alt="«Что нового в 0.5.10» over the timetable lists the study-mode hint, «Заполнить шапку формы 28» and the release dialog itself, with «Понятно» underneath. The group code «ИВТ-31» is visible behind the dialog." %}
</div>

After an update, signed-in users see «Что нового в 0.5.10» (what’s new in 0.5.10), with three notes and a «Понятно» (got it) button. The device remembers the version shown. On a fresh installation, it records the version silently before the first sign-in.

## Preparing for RuStore

A separate Android build, listing materials and a privacy policy have been prepared for RuStore. «Политика конфиденциальности» (privacy policy) opens from settings. The store build uses the regular release signing key and adds 5,000 to the build number, giving version 0.5.10 the code 5,027. The built-in GitHub updater is disabled in that build. The repository includes instructions for uploading the package and submitting it for moderation. It contains no public RuStore listing URL at this revision.

## Conclusions

1. When moving hours between systems, check the period before writing and show the proposed change for each cell. An incorrect month can then be caught at the preview stage.
2. A study mode can resolve an ambiguous workload row only when the match is unique. When several rows match and group data is incomplete, leave the choice to the teacher.
3. For a background task, show both the requested interval and the last successful check. The interval alone cannot tell someone whether mail was checked while the screen was off.

## Availability

- [Source code and releases](https://github.com/nikita-konkin/volgatech.corp)
- [Web app](https://konkin-nikita.ru/volgatech.corp/)
- [Privacy policy](https://github.com/nikita-konkin/volgatech.corp/blob/91396099ea8d29585c2c833aa6debc8ce253f849/PRIVACY.md)
