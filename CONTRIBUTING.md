# Contributing to Flappy Bird Terminal

We love contributions! Since this is a terminal-based game, focus is usually on performance, visuals, and accessibility.

## 🛠️ How to Contribute

1. **Fork the Repository**: Create your own copy of the project.
2. **Setup**: Install the dependencies (`pip install windows-curses` on Windows).
3. **Branching**: Create a feature branch (`git checkout -b feature/AmazingFeature`).
4. **Code Styles**: 
   - Keep the code modular using classes.
   - Use `delta-time` (`dt`) for any new physics logic.
   - Use `addstr` optimizations to minimize screen flickering.
5. **Commit**: Keep your commit messages descriptive.
6. **Pull Request**: Open a PR describing your changes.

## 💡 Ideas for Contribution
- New power-ups (e.g., a shield or double points).
- Additional ASCII bird skins.
- Audio support using `winsound` (Windows) or simple terminal beeps.
- Achievement systems.

## 🛑 Rules
- No external libraries other than `curses` and standard Python libs.
- Must remain compatible with Windows, macOS, and Linux.

Happy coding! 🚀
