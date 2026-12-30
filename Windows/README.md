# Windows x64

This branch builds a native Qt client from telegramdesktop/tdesktop 7.6.0 (9c7a5c6e2981217889822d18931b10a25316fadd) with styles derived from TelegramMessenger/telegram-macos 46a3378ec05122a2adddd6ba32e0419f6c770a26. It does not execute Swift, AppKit or Loom on Windows.

## Build

Push a change under Windows/ or .github/workflows/windows.yml on the windows branch. The workflow adapts the upstream Windows CI job for one x64 Debug target with TDESKTOP_API_TEST=ON. Automatic updates and crash reports are disabled. The artifact should contain Telegram.exe and two optional themes. A personal production build needs its own API configuration.

For local reproduction, use a fresh recursive checkout of tdesktop at the exact revision above, with Git, Python 3 and the toolchain in its docs/building-win.md. From the macOS fork root, apply the changes once with

    python Windows/port.py C:\TBuild\tdesktop

This modifies the tdesktop checkout and lib_ui in place. Use a disposable checkout. Then follow the dependency preparation, configure and build steps in .github/workflows/windows.yml. The runner cleanup is only for disposable hosted workers. Never run cleanup on a personal machine.

## Scope

The generator reads whitePalette and nightAccentPalette from packages/ColorPalette/Sources/ColorPalette/ColorPalette.swift. Each theme uses 51 mapped colors and a solid background. Outgoing bubbles use the first gradient stop. The bottom panel uses the geometry in packages/ChatListUI/Sources/ChatListUI/Loom/main.tabbar.loom with Qt icons and four actions. Other row, header, button and bubble sizes are approximations. Theme files imported independently change only colors and wallpaper.

The Telegram Desktop navigation model, profile, login, calls, settings, media and other screens remain Qt implementations. The Mac glass effect, animated icons, badge behavior, reordering and exact typography are not reproduced. Visual parity has not been established.
