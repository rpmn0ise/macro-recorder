"""English strings."""

STRINGS = {
    'app.data_unavailable': 'Data folder unavailable:\n{error}',
    'app.already_open': 'The application is already running.',
    'app.capture_failed': 'Cannot capture keyboard and mouse:\n{error}',
    'app.error': 'Error',
    'app.log_hint': 'Details in the log file:\n{path}',
    'action.record': 'Record',
    'action.play': 'Play',
    'action.pause': 'Pause',
    'action.stop': 'Emergency stop',
    'action.color': 'Wait for color',
    'hotkey.need_modifier': 'Add Ctrl, Alt or Shift (or use an F key or a numpad key).',
    'hotkey.used_by_action': 'Already used by “{name}”.',
    'hotkey.used_by_macro': 'Already used by the macro “{name}”.',
    'hotkey.single_letter': 'A single letter cannot be a global hotkey: it would be blocked everywhere. Add Ctrl, Alt or Shift.',
    'hotkey.distinct': 'Each hotkey must use a different key.',
    'mod.ctrl': 'Ctrl',
    'mod.alt': 'Alt',
    'mod.shift': 'Shift',
    'mod.win': 'Win',
    'key.backspace': 'Backspace',
    'key.tab': 'Tab',
    'key.enter': 'Enter',
    'key.shift': 'Shift',
    'key.ctrl': 'Ctrl',
    'key.alt': 'Alt',
    'key.pause': 'Pause',
    'key.capslock': 'Caps Lock',
    'key.esc': 'Esc',
    'key.space': 'Space',
    'key.pageup': 'Page Up',
    'key.pagedown': 'Page Down',
    'key.end': 'End',
    'key.home': 'Home',
    'key.left': 'Left',
    'key.up': 'Up',
    'key.right': 'Right',
    'key.down': 'Down',
    'key.printscreen': 'Print Screen',
    'key.insert': 'Insert',
    'key.delete': 'Delete',
    'key.lwin': 'Win',
    'key.rwin': 'Right Win',
    'key.menu': 'Menu',
    'key.numpad': 'Num {digit}',
    'key.numlock': 'Num Lock',
    'key.scrolllock': 'Scroll Lock',
    'key.lshift': 'Shift',
    'key.rshift': 'Right Shift',
    'key.lctrl': 'Ctrl',
    'key.rctrl': 'Right Ctrl',
    'key.lalt': 'Alt',
    'key.ralt': 'Right Alt',
    'button.left': 'left',
    'button.title.left': 'Left',
    'button.right': 'right',
    'button.title.right': 'Right',
    'button.middle': 'middle',
    'button.title.middle': 'Middle',
    'button.x1': 'side 1',
    'button.title.x1': 'Side 1',
    'button.x2': 'side 2',
    'button.title.x2': 'Side 2',
    'label.held': '  · held {ms} ms',
    'label.move': 'Move ({x}, {y})',
    'label.move_rel': 'Relative motion ({dx}, {dy})',
    'label.click': 'Click {button} ({x}, {y}){held}',
    'label.mouse_down': 'Press {button} button ({x}, {y})',
    'label.mouse_up': 'Release {button} button ({x}, {y})',
    'label.key_tap': 'Key {key}{held}',
    'label.key_down': 'Press {key}',
    'label.key_up': 'Release {key}',
    'label.scroll': 'Scroll {amount}',
    'label.hscroll': 'Horizontal scroll {amount}',
    'label.color_continue': 'Wait for color #{color} at ({x}, {y})  · {seconds} s, then continue',
    'label.color_stop': 'Wait for color #{color} at ({x}, {y})  · {seconds} s, else stop',
    'label.loop_start': 'Repeat × {times}',
    'label.loop_end': 'End of repeat',
    'label.run_macro': 'Run “{name}” × {times}',
    'label.unknown_macro': 'macro?',
    'label.wait': 'Wait',
    'macro.default_name': 'New macro',
    'macro.unnamed': 'Untitled',
    'macro.copy_name': '{name} (copy)',
    'macro.restored_name': '{name} (restored)',
    'macro.recovered_name': '{name} (recovered)',
    'macro.training_name': 'Practice macro',
    'error.unknown_action': 'unknown or malformed action',
    'error.bad_value': 'invalid value for “{key}”',
    'error.unknown_button': 'unknown mouse button',
    'error.bad_text': 'invalid action text',
    'error.no_key': 'no key defined',
    'error.format': 'unrecognized macro format',
    'error.action_list': 'invalid action list',
    'error.bad_macro': 'invalid macro: {error}',
    'error.too_big': 'file too large',
    'error.read': 'cannot read: {error}',
    'error.restored_bak': '{name}: restored from the backup copy',
    'error.id_exists': 'a macro with this identifier already exists',
    'error.backup_big': 'backup too large',
    'error.backup_bad': 'unreadable backup: {error}',
    'player.finished': 'Playback finished',
    'player.stopped': 'Playback stopped',
    'player.error': 'Playback error: {error}',
    'player.missing_macro': 'Macro not found: “{name}”',
    'player.recursion': '“{name}” calls itself: playback stopped',
    'player.color_timeout': 'Color #{color} did not appear at ({x}, {y})',
    'win.refused': 'Windows rejected the input (is the target running as administrator?)',
    'win.hook_failed': 'could not install the hook',
    'win.raw_failed': 'Raw Input unavailable',
    'win.thread_timeout': 'the capture thread is not responding',
    'capture.title': 'Capture error',
    'capture.message': 'Something went wrong while capturing: some actions may be missing.\n{error}',
    'capture.color_unreadable': 'Could not read the color under the mouse: no wait was added.',
    'status.ready': 'Ready',
    'status.settings_not_saved': 'Settings not saved: {error}',
    'status.tutorial_blocked': 'Stop playback or cancel the schedule before starting the tutorial.',
    'status.settings_saved': 'Settings saved',
    'status.files_to_check': '{count} file(s) to check: {error}',
    'status.exported': 'Macro exported',
    'status.imported': 'Macro imported. Check its actions before running it.',
    'status.backed_up': '{count} macro(s) backed up',
    'status.restored': '{added} macro(s) restored, {same} already present',
    'status.select_lines': 'Select the lines to repeat.',
    'status.cuts_loop': 'The selection cuts through an existing repeat block.',
    'status.select_one': 'Select a single action.',
    'status.color_added': 'Color wait added',
    'status.recording': 'Recording…',
    'status.recorded': '{count} actions recorded',
    'status.nothing_recorded': 'No action recorded',
    'status.schedule_cancelled': 'Schedule cancelled',
    'status.schedule_sleep': 'Scheduled playback skipped (PC was asleep)',
    'status.schedule_busy': 'Scheduled playback skipped: the tool was busy',
    'status.recovery_failed': 'Could not write the recovery file: {error}',
    'status.tutorial_recording': 'Tutorial: recording (simulation)',
    'status.tutorial_playing': 'Tutorial: playback (simulation)',
    'status.tutorial': 'Tutorial in progress',
    'status.countdown': 'Starting in {seconds} s…',
    'status.recording_count': 'Recording… {count} actions',
    'status.recording_paused': 'Recording paused',
    'status.playback_paused': 'Playback paused',
    'status.waiting_target': 'Waiting for {process}…',
    'status.progress': '{name} · pass {pass_} · action {index}',
    'status.scheduled': '{name} in {clock}',
    'status.target': '{text}  ·  target: {process}',
    'main.favorite': 'Favorite',
    'main.name_placeholder': 'Macro name',
    'main.hotkey': 'Hotkey…',
    'main.hotkey_tip': 'Key that runs this macro from anywhere',
    'main.macro_menu': 'Macro ▾',
    'main.duplicate': 'Duplicate',
    'main.set_folder': 'Move to folder…',
    'main.export': 'Export…',
    'main.delete': 'Delete',
    'main.description_placeholder': 'Description (optional)',
    'main.record': '●  Record',
    'main.finish': '■  Finish',
    'main.play': '▶  Play',
    'main.pause': '⏸  Pause',
    'main.stop': '■  Stop',
    'main.clicks_only': 'Clicks only',
    'main.clicks_only_tip': 'Record clicks and keys, without mouse movements.\nTiming between actions is kept.',
    'main.minibar': 'Mini bar',
    'main.schedule': 'Schedule…',
    'main.cancel_schedule': 'Cancel schedule',
    'main.add': 'Add',
    'main.edit': 'Edit',
    'main.repeat': 'Repeat…',
    'main.repeat_tip': 'Repeat the selected lines',
    'main.insert': '● Insert',
    'main.insert_tip': 'Record a section after the selected line',
    'main.accelerate': 'Speed up…',
    'main.delete_tip': 'Del',
    'main.undo_tip': 'Undo (Ctrl+Z)',
    'main.redo_tip': 'Redo (Ctrl+Y)',
    'main.hide_moves': 'Hide mouse moves',
    'main.repetition': 'REPEAT',
    'main.mode_count': 'Number of times',
    'main.mode_forever': 'Loop until stopped',
    'main.speed': 'Speed × ',
    'main.gap': 'Gap: ',
    'main.guide': 'User guide',
    'main.settings': 'Settings',
    'main.back': '←  Back to macros',
    'main.library_title': 'LIBRARY',
    'main.search': 'Search…  (Ctrl+F)',
    'main.sort_name': 'Sort by name',
    'main.sort_recent': 'Recent first',
    'main.new_macro': '+  New macro',
    'main.library_menu': 'Library ▾',
    'main.import': 'Import a macro…',
    'main.backup': 'Full backup…',
    'main.restore': 'Restore a backup…',
    'main.trash': 'Trash…',
    'tray.open': 'Open',
    'tray.record': 'Record / finish',
    'tray.stop': 'Stop',
    'tray.quit': 'Quit',
    'tray.still_running': 'Still running near the clock.',
    'menu.favorite_add': 'Add to favorites',
    'menu.favorite_remove': 'Remove from favorites',
    'menu.play': 'Play',
    'menu.edit': 'Edit…',
    'menu.delay': 'Change delay…',
    'menu.color_before': 'Wait for a color before this click…',
    'menu.repeat': 'Repeat selection…',
    'menu.record_after': 'Record after this line',
    'menu.copy': 'Copy',
    'menu.cut': 'Cut',
    'menu.paste': 'Paste',
    'menu.up': 'Move up',
    'menu.down': 'Move down',
    'list.duration': 'Duration: {time}',
    'list.hidden': '{count} moves hidden  ·  {text}',
    'list.none': 'No macro.\n\nClick “New macro” or press {record} to start recording.',
    'list.empty': """This macro is empty.

1. {record}: start recording
2. Do your actions ({color}: wait for the color under the mouse)
3. {record}: finish
4. {play}: replay   ·   {stop}: emergency stop""",
    'table.number': '#',
    'table.time': 'Time',
    'table.delay': 'Delay before',
    'table.action': 'Action',
    'library.favorites': '★ Favorites',
    'library.no_folder': 'No folder',
    'dlg.cannot_save': 'Cannot save',
    'dlg.settings_not_saved': 'Settings not saved',
    'dlg.cannot_duplicate': 'Cannot duplicate',
    'dlg.cannot_delete': 'Cannot delete',
    'dlg.cannot_export': 'Cannot export',
    'dlg.cannot_import': 'Cannot import',
    'dlg.cannot_restore': 'Cannot restore',
    'dlg.hotkey_refused': 'Hotkey refused',
    'dlg.delete_title': 'Delete',
    'dlg.delete_text': 'Delete “{name}”?{note}\nIt can still be recovered from the trash.',
    'dlg.used_by': '\nIt is run by: {names}.',
    'dlg.export': 'Export',
    'dlg.import': 'Import',
    'dlg.backup': 'Full backup',
    'dlg.restore': 'Restore',
    'filter.macro': 'Macro (*.json)',
    'filter.archive': 'Archive (*.zip)',
    'dlg.delay_title': 'Delay',
    'dlg.delay_label': 'Delay before these {count} action(s), in ms:',
    'dlg.repeat_title': 'Repeat',
    'dlg.repeat_label': 'Number of times:',
    'dlg.rerecord_title': 'Record again',
    'dlg.rerecord_text': 'Replace the actions of “{name}”?\n(To add a section, use “Insert”.)',
    'dlg.replace': 'Replace',
    'dlg.recovery_title': 'Recovery',
    'dlg.recovery_text': 'An interrupted recording was found. Recover it?',
    'dlg.recover': 'Recover',
    'dlg.conflict_title': 'Hotkey conflict',
    'dlg.conflict_text': 'These macros use a key you are assigning to a global hotkey:\n{list}\n\nContinuing will remove their hotkey.',
    'dlg.conflict_yes': 'Remove and save',
    'common.cancel': 'Cancel',
    'common.ok': 'OK',
    'common.yes': 'Yes',
    'file.folder': 'Folder',
    'file.folder_label': 'Folder name (empty = none):',
    'file.look_in': 'Folder:',
    'file.name': 'Name:',
    'file.type': 'Type:',
    'file.save': 'Save',
    'file.open': 'Open',
    'file.overwrite_title': 'Replace file',
    'file.overwrite_text': '{name} already exists. Replace it?',
    'keys.press': 'Press a key…',
    'keys.choose': 'Choose a key',
    'color.read_here': 'Read color at X, Y (in 3 s)',
    'color.read_mouse': 'Pick the point under the mouse (in 3 s)',
    'color.picker': 'Color picker',
    'color.unreadable': 'Cannot read a color there.',
    'type.click': 'Click',
    'type.key_tap': 'Key',
    'type.wait': 'Wait',
    'type.wait_color': 'Wait for a color',
    'type.run_macro': 'Run a macro',
    'type.loop_start': 'Start of repeat',
    'type.loop_end': 'End of repeat',
    'type.move': 'Move',
    'type.scroll': 'Scroll',
    'type.mouse_down': 'Press a button',
    'type.mouse_up': 'Release a button',
    'type.key_down': 'Press a key',
    'type.key_up': 'Release a key',
    'type.move_rel': 'Relative motion',
    'act.edit_title': 'Edit action',
    'act.add_title': 'Add action',
    'act.color_title': 'Wait for the screen before this click',
    'act.keep': 'Continue anyway if it does not appear',
    'act.notches': ' notches',
    'field.delay': 'Delay before',
    'field.button': 'Button',
    'field.name': 'Key',
    'field.macro_id': 'Macro',
    'field.x': 'X',
    'field.y': 'Y',
    'field.dx': 'X offset',
    'field.dy': 'Y offset',
    'field.hold': 'Press duration',
    'field.amount': 'Scroll (+ up)',
    'field.color': 'Color',
    'field.tolerance': 'Tolerance',
    'field.timeout': 'Wait at most',
    'field.times': 'Number of times',
    'field.type': 'Type',
    'act.incomplete': 'Incomplete action',
    'act.need_key': 'Choose a key first.',
    'act.need_color': 'Colors are written as #RRGGBB.',
    'act.need_macro': 'There is no other macro to run.',
    'set.hotkeys': 'Hotkeys',
    'set.recording': 'Recording',
    'set.moves': 'Record mouse movements',
    'set.camera_never': 'No (desktop and apps)',
    'set.camera_right': 'While right-clicking (e.g. Roblox)',
    'set.camera_always': 'Always (first person / Shift Lock)',
    'set.alt_tab': 'Do not record Alt+Tab',
    'set.precision': 'Movement precision',
    'set.camera': 'Camera (games)',
    'set.countdown': 'Countdown',
    'set.playback': 'Playback and target',
    'set.use_target': 'Target a specific process',
    'set.target_placeholder': 'e.g. notepad.exe',
    'set.focus': 'Wait while the target is not in the foreground',
    'set.relative': 'Adjust clicks if the target window moved',
    'set.target': 'Target process',
    'set.comfort': 'Comfort',
    'set.sounds': 'Sounds at start and end',
    'set.minibar': 'Show the mini bar',
    'set.tray': 'Closing the window keeps it near the clock',
    'set.language': 'Language',
    'set.save': 'Save settings',
    'set.need_target': 'Choose or type a process, or turn targeting off.',
    'hk.title': 'Macro hotkey',
    'hk.run': 'Run “{name}” with:',
    'hk.remove': 'Remove hotkey',
    'acc.title': 'Speed up the macro',
    'acc.note': 'Removes mouse travel and caps delays.\nLoading times (2 s or more) and added waits are kept.',
    'acc.repeat': 'Repeated click on the same spot',
    'acc.change': 'Click elsewhere (a menu may open)',
    'sch.title': 'Schedule playback',
    'sch.intro': '“{name}” will start (keep the tool open and the PC on):',
    'sch.in': 'After a delay',
    'sch.at': 'At a specific time',
    'sch.when': 'When',
    'sch.delay': 'Delay',
    'sch.time': 'Time',
    'trash.title': 'Trash',
    'trash.choose': 'Select the macros to restore.',
    'trash.empty': 'The trash is empty.',
    'mini.record': 'Record / finish',
    'mini.play': 'Play',
    'mini.pause': 'Pause',
    'mini.stop': 'Stop',
    'mini.show': 'Open the window',
    'practice.title': 'Practice area',
    'practice.note': 'Simulation: nothing is sent to Windows.',
    'practice.button': 'Button {number}',
    'practice.menu': 'Open menu',
    'practice.ok': 'Confirm',
    'coach.quit': 'Quit',
    'coach.skip': 'Skip',
    'coach.restart': 'Restart',
    'coach.next': 'Next',
    'coach.start': 'Start',
    'coach.done': 'Finish',
    'guide.tutorials': 'Interactive tutorials',
    'guide.search': 'Search the guide…',
    'tuto.bases.title': 'Getting started',
    'tuto.bases.summary': 'Create, record, replay, stop and adjust a macro.',
    'tuto.bases.welcome.title': 'Welcome to Macro Recorder',
    'tuto.bases.welcome.text': 'This tour covers the essentials and takes about three minutes.<br><br>It uses a practice macro that is not saved to your library. You can quit at any time and restart it from the user guide.',
    'tuto.bases.create.title': 'Create a macro',
    'tuto.bases.create.text': 'Click <b>New macro</b>.',
    'tuto.bases.record.title': 'Start recording',
    'tuto.bases.record.text': 'Click <b>Record</b>, or press <b>{record}</b>.',
    'tuto.bases.act.title': 'Perform the actions',
    'tuto.bases.act.text': 'In the practice area, click buttons <b>1</b>, <b>2</b> then <b>3</b>.<br>The delay between clicks is measured.',
    'tuto.bases.finish.title': 'Finish recording',
    'tuto.bases.finish.text': 'Click <b>Finish</b>, or press <b>{record}</b>.',
    'tuto.bases.list.title': 'The action list',
    'tuto.bases.list.text': 'Each line shows the time, the delay before it and the action. The macro is saved automatically.',
    'tuto.bases.replay.title': 'Replay the macro',
    'tuto.bases.replay.text': 'Click <b>Play</b>, or press <b>{play}</b>. Watch the cursor in the practice area.',
    'tuto.bases.stop.title': 'Emergency stop',
    'tuto.bases.stop.text': 'A macro can loop forever. Click <b>Play</b>, then interrupt it with <b>Stop</b> or the <b>{stop}</b> key.<br>This key works from any program.',
    'tuto.bases.delay.title': 'Adjust a delay',
    'tuto.bases.delay.text': '<b>Double-click</b> a value in the “Delay before” column, type another number, then press Enter.',
    'tuto.bases.end.title': 'Tour complete',
    'tuto.bases.end.text': 'You know the essentials.<br><br>More chapters (color waits, repeats, organizing, settings) are available in the <b>User guide</b>.',
    'tuto.couleur.title': 'Wait for a color',
    'tuto.couleur.summary': 'Click only once the menu is actually on screen.',
    'tuto.couleur.why.title': 'Why wait for a color',
    'tuto.couleur.why.text': 'A menu can take more or less time to open. Instead of a fixed delay, the macro can wait for a given color to appear on screen.',
    'tuto.couleur.record.title': 'Start recording',
    'tuto.couleur.record.text': 'Click <b>Record</b>, or press <b>{record}</b>.',
    'tuto.couleur.open.title': 'Open the menu',
    'tuto.couleur.open.text': 'Click <b>Open menu</b> and wait for the <b>Confirm</b> button to appear.',
    'tuto.couleur.mark.title': 'Mark the color',
    'tuto.couleur.mark.text': 'Put the mouse over the green <b>Confirm</b> button without clicking, then press <b>{color}</b>.',
    'tuto.couleur.click.title': 'Click and finish',
    'tuto.couleur.click.text': 'Click <b>Confirm</b>, then finish with <b>{record}</b> or the <b>Finish</b> button.',
    'tuto.couleur.check.title': 'Check the playback',
    'tuto.couleur.check.text': 'Click <b>Play</b>. The macro waits for the green button before clicking.',
    'tuto.couleur.end.title': 'Chapter complete',
    'tuto.couleur.end.text': 'On a real screen, pick a point whose color only exists while the menu is open.',
    'tuto.boucles.title': 'Repeat actions',
    'tuto.boucles.summary': 'Create a repeated block inside a macro.',
    'tuto.boucles.select.title': 'Select the lines',
    'tuto.boucles.select.text': 'Click the first line, then hold <b>Shift</b> and click the last one.',
    'tuto.boucles.create.title': 'Create the repeat',
    'tuto.boucles.create.text': 'Click <b>Repeat…</b>, enter the number of passes and confirm.',
    'tuto.boucles.check.title': 'Check the playback',
    'tuto.boucles.check.text': 'Click <b>Play</b> and watch the block repeat.',
    'tuto.boucles.end.title': 'Chapter complete',
    'tuto.boucles.end.text': 'The repeat settings below the list repeat the whole macro.',
    'tuto.rangement.title': 'Organize your macros',
    'tuto.rangement.summary': 'Favorites and folders.',
    'tuto.rangement.star.title': 'Add to favorites',
    'tuto.rangement.star.text': 'Click the star to the left of the name.',
    'tuto.rangement.folder.title': 'Create a folder',
    'tuto.rangement.folder.text': 'Open <b>Macro ▾</b>, choose <b>Move to folder…</b>, type a name and confirm.',
    'tuto.rangement.library.title': 'The library',
    'tuto.rangement.library.text': 'The macro now appears in favorites. Search covers name, description and folder. The <b>Library</b> menu offers a full backup.',
    'tuto.parametres.title': 'Settings',
    'tuto.parametres.summary': 'Hotkeys, recording, playback and comfort.',
    'tuto.parametres.open.title': 'Open the settings',
    'tuto.parametres.open.text': 'Click <b>Settings</b>.',
    'tuto.parametres.overview.title': 'Overview',
    'tuto.parametres.overview.text': '<b>Hotkeys</b>: global keys.<br><b>Recording</b>: movements, game camera, countdown.<br><b>Playback and target</b>: target program.<br><b>Comfort</b>: sounds, mini bar, tray icon, language.<br><br>Nothing is changed during the tour.',
    'tuto.parametres.back.title': 'Back to the macros',
    'tuto.parametres.back.text': 'Click <b>Back to macros</b>.',
    'guide.quickstart.title': 'Quick start',
    'guide.quickstart.body': """
<p><b>New to the tool?</b> Start the “Getting started” tutorial at the top of this page.</p>
<p>Macro Recorder records your clicks and keys, then replays them as many times as you like.</p>
<ol>
<li>Click <b>New macro</b> and give it a name.</li>
<li>Press <b>{record}</b> (or the Record button).</li>
<li>Do your actions in the app or game.</li>
<li>Press <b>{record}</b> again to finish.</li>
<li>Press <b>{play}</b> to replay. <b>{stop}</b> stops everything at once.</li>
</ol>
<p>Everything is saved automatically. Try it first in Notepad.</p>
""",
    'guide.screen.title': 'The main screen',
    'guide.screen.body': """
<h3>Left</h3>
<p>The library (search, sort, folders), then the New macro, Library, Settings and Guide buttons.</p>
<h3>Center</h3>
<ul>
<li>Name, description, favorite, hotkey and the Macro menu.</li>
<li>The Record, Play, Pause and Stop buttons.</li>
<li>The action list, with the time, delay before and description of each action.</li>
<li>Editing tools, then repeat settings and duration.</li>
</ul>
<h3>Bottom</h3>
<p>Current state (red dot: recording, orange: playback, yellow: waiting), hotkeys and version number.</p>
""",
    'guide.record.title': 'Recording',
    'guide.record.body': """
<ul>
<li><b>{record}</b> starts and finishes. <b>{pause}</b> pauses: paused time is not counted.</li>
<li>Left, right, middle and side clicks, the wheel, keys and held keys are recorded with their real delays.</li>
<li><b>Clicks only</b>: the mouse is no longer tracked, but the time between clicks is kept.</li>
<li>Started with {record} from another program on a non-empty macro, recording creates a <b>new</b> macro. With the button, you are asked before replacing.</li>
<li><b>● Insert</b> adds a section after the selected line without erasing anything.</li>
<li>Actions made inside the Macro Recorder window are not recorded.</li>
<li>If the tool closes while recording, it offers to recover it at the next start.</li>
</ul>
""",
    'guide.replay.title': 'Playback',
    'guide.replay.body': """
<ul>
<li><b>{play}</b> runs the displayed macro, <b>{pause}</b> pauses and resumes.</li>
<li><b>{stop}</b> is the emergency stop: keys and buttons are released.</li>
<li><b>Repeat</b>: a number of times, or a loop until stopped.</li>
<li><b>Speed</b>: scales delays and press durations (a press lasts at least 30 ms).</li>
<li><b>Gap</b>: wait between two passes, not affected by speed.</li>
<li><b>Schedule…</b>: start in a few minutes or at a given time. Keep the tool open, the PC on and the session unlocked.</li>
</ul>
""",
    'guide.color.title': 'Wait for a color',
    'guide.color.body': """
<p>The best way to stop clicking before a menu is open: the macro waits until the screen has the right color at a given point.</p>
<h3>While recording</h3>
<ol>
<li>Open your menu.</li>
<li>Put the mouse over something that only exists while the menu is shown.</li>
<li>Press <b>{color}</b> (a beep confirms), then click.</li>
</ol>
<h3>On an existing macro</h3>
<ol>
<li>Right-click a click, then <b>Wait for a color before this click</b>.</li>
<li>Press <b>Read color at X, Y</b>: the window becomes invisible for 3 seconds.</li>
<li>Open the menu during that time, then confirm.</li>
</ol>
<h3>Settings</h3>
<ul>
<li><b>Tolerance</b>: accepted difference. Raise it for animated or hovered elements.</li>
<li><b>Wait at most</b>: after this delay, playback stops (or continues, as you choose).</li>
<li>Exclusive full screen may prevent reading colors: play in windowed mode.</li>
</ul>
""",
    'guide.edit.title': 'Editing actions',
    'guide.edit.body': """
<ul>
<li><b>Double-click</b> “Delay before” to change a delay, elsewhere to edit the action.</li>
<li><b>Add</b>: click, key, wait, color, wheel, move, another macro…</li>
<li><b>Right-click</b>: delay of several lines, copy, cut, paste (also across macros), duplicate, repeat, move up, move down, delete.</li>
<li>Ctrl or Shift + click selects several lines.</li>
<li><b>Hide mouse moves</b> lightens the list. The moves stay in the macro.</li>
<li>↶ and ↷ undo and redo.</li>
</ul>
""",
    'guide.chain.title': 'Repeat and chain',
    'guide.chain.body': """
<h3>Repeat a block</h3>
<p>Select lines, click <b>Repeat…</b> and choose the number of times. Two markers appear and the lines between them are indented. Blocks can be nested.</p>
<h3>Run another macro</h3>
<p><b>Add</b>, type <b>Run a macro</b>. The called macro uses its actions, not its own repeat or speed settings. A macro cannot call itself.</p>
""",
    'guide.accelerate.title': 'Speed up',
    'guide.accelerate.body': """
<p><b>Speed up…</b> removes mouse travel and caps delays:</p>
<ul>
<li><b>Repeated click on the same spot</b>: short delay (180 ms suggested).</li>
<li><b>Click elsewhere</b>: longer delay, since a menu may have opened (600 ms suggested).</li>
</ul>
<p>Waits of 2 s or more, added waits, press durations, drag and drop and camera motion are kept. Duplicate the macro first to keep the original.</p>
""",
    'guide.organize.title': 'Organizing macros',
    'guide.organize.body': """
<ul>
<li>☆ marks a favorite. <b>Macro ▾ &gt; Move to folder</b> creates or picks a folder.</li>
<li>Search covers name, description and folder. Sort by name or recent use.</li>
<li><b>Library ▾</b>: import a macro, <b>full backup</b> (.zip), restore (never overwrites) and trash.</li>
<li>The full backup holds the macros, not the settings.</li>
<li>Check the actions of a macro received from someone before running it: it acts as you.</li>
</ul>
""",
    'guide.hotkeys.title': 'Hotkeys',
    'guide.hotkeys.body': """
<table cellpadding="6">
<tr><td><b>{record}</b></td><td>Record / finish</td></tr>
<tr><td><b>{play}</b></td><td>Play</td></tr>
<tr><td><b>{pause}</b></td><td>Pause / resume</td></tr>
<tr><td><b>{stop}</b></td><td>Emergency stop, also cancels countdown and schedule</td></tr>
<tr><td><b>{color}</b></td><td>Wait for color (while recording)</td></tr>
</table>
<p>They work even when another program is in the foreground and are changed in Settings. A single letter is not allowed. <b>Hotkey…</b>, at the top of a macro, gives it its own key: Ctrl, Alt or Shift with a key, or an F or numpad key.</p>
<h3>Inside the window</h3>
<p>Ctrl+N new macro · Ctrl+F search · Ctrl+Z / Ctrl+Y undo, redo · Ctrl+C / X / V copy, cut, paste · Ctrl+D duplicate · Alt+↑ / ↓ move · Del delete.</p>
""",
    'guide.games.title': 'Games and Roblox',
    'guide.games.body': """
<ul>
<li>To turn the camera: <b>Settings &gt; Camera (games)</b>, “While right-clicking” for Roblox, “Always” in first person.</li>
<li>If the game runs as administrator, run Macro Recorder as administrator too.</li>
<li>Playback is blind: keep the same window size and starting point of view.</li>
<li><b>Rules</b>: many online games restrict macros. Roblox forbids cheating and disruptive automation. Check the rules before automating; you use this at your own risk. The tool bypasses neither anti-cheat nor idle detection.</li>
</ul>
""",
    'guide.settings.title': 'Settings',
    'guide.settings.body': """
<h3>Recording</h3>
<ul>
<li><b>Mouse movements</b> and their <b>precision</b> (smaller = more faithful, more lines).</li>
<li><b>Camera (games)</b>: records relative motion.</li>
<li><b>Do not record Alt+Tab</b>.</li>
<li><b>Countdown</b> before starting.</li>
</ul>
<h3>Playback and target</h3>
<ul>
<li><b>Target a process</b>: playback can wait for that program to be in the foreground, and adjust clicks if its window moved (macros recorded with targeting on).</li>
</ul>
<h3>Comfort</h3>
<ul>
<li><b>Sounds</b> at start and end.</li>
<li><b>Mini bar</b>: a small always-visible bar, the only separate window. Keep it away from where the macro clicks.</li>
<li><b>Keep near the clock</b> on close: hotkeys stay active.</li>
<li><b>Language</b>: French or English, applied immediately.</li>
</ul>
""",
    'guide.trouble.title': 'Troubleshooting',
    'guide.trouble.body': """
<h3>Clicks come too early</h3><p>Add a color wait, or increase the delay.</p>
<h3>Clicks land in the wrong place</h3><p>The window changed size or position, or Windows scaling changed. Record again, or enable targeting with adjustment.</p>
<h3>Nothing happens in one program</h3><p>It is probably running as administrator: start the tool the same way.</p>
<h3>Playback stays “waiting”</h3><p>The target process is not in the foreground, or its name is wrong (Task Manager &gt; Details).</p>
<h3>A key stays pressed</h3><p>Only a forced stop of the process can cause this: press the key once.</p>
<h3>Cannot be captured</h3><p>Ctrl+Alt+Del, Win+L and Windows permission prompts.</p>
<h3>Capture error</h3><p>Check the log file <b>macro-recorder.log</b> in the data folder.</p>
""",
    'guide.privacy.title': 'Privacy and files',
    'guide.privacy.body': """
<p>Everything stays on your PC: no account, no network, no telemetry, no ads.</p>
<p>Data lives in <b>%APPDATA%\\\\MacroRecorder</b>: macros as JSON (with a .bak copy), trash, settings and the error log.</p>
<p><b>Warning</b>: whatever you type while recording is stored as is in the macro. Never record a password.</p>
""",
    'list.at_speed': '  (≈ {time} at × {speed})',
}
