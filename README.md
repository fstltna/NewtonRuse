# NewtonRuse

Version 1.0.0. See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

A masked ball of bluff and nerve for the MessagePad 2000/2100 (Newton OS 2.1): the Newton version of [HollyRuse](https://github.com/fstltna/HollyRuse). Play against the Newton (Easy, Medium or Hard) or against a friend, handing the Newton over between turns.

![Lining up, a duel and the end of a game, from the test simulator](screenshots.png)

## Rules

House Saffron is black on white, House Juniper white on black. Everybody wears a mask, and only you know your own figures. Find the rival music box, or leave the rivals nobody who can walk.

- Line up your 24 figures in your three home rows. Three places stay empty.
- Move one figure one square a turn, never slanting.
- Step onto a rival to duel. Both masks come off for good, the higher number stays, and equal numbers both leave.
- Whoever stands in a spotlight (a star) counts one stronger.
- Nobody can enter a fountain.
- A hundred turns without a duel end the ball in a draw.

| Mask | How many | Strength | Special |
|---|---|---|---|
| Lion | 1 | 8 | Loses to the Fox |
| Bear | 1 | 7 | Loses to the Fox |
| Stag | 2 | 6 | |
| Wolf | 3 | 5 | |
| Ram | 3 | 4 | |
| Owl | 2 | 3 | Can peek behind a neighbor's mask instead of moving, which unmasks the Owl |
| Hare | 5 | 2 | Can leap over one neighbor or fountain, which unmasks it. Shuts trapdoors safely |
| Fox | 2 | 1 | Beats the Lion and the Bear, whoever starts the duel |
| Trapdoor | 4 | | Never moves. Takes one visitor with it |
| Music box | 1 | | Never moves. Lose it and you lose the game |

## Playing

Tap two places to swap them, or **Shuffle**, then **Start**. In the game tap a figure, then a marked square. **Hint** suggests a move. Tap a duel to go on at once.

An eye marks your figures whose mask the rivals know. The row below the floor counts the rivals: black dots are still there, white ones have left. Tap a picture there, or any rival, to read about it.

You and the Newton take turns to go first. The game in progress, your last lineup, and your wins and losses are kept. The **i** button has Help, About and Prefs (sound).

The Newton only uses what it has seen. It imagines ways the hidden masks could be dealt and plays the move that does best on average. Medium thinks for up to about 3 seconds and Hard for about 7.

It has no demo game, animation or keyboard control, unlike HollyRuse.

## Installing

Install `NewtonRuse.pkg` (about 97 KB) like any other package. It works with the screen upright or sideways.

## Files

`NewtonRuse.pkg` is the package. `NewtonRuse.ns` and `NewtonRuse.f` (Mac line ends, for NTK) are joined from `src/` by `python3 pkg/join.py`: change things in `src/`. `tools/` makes the pictures (from HollyRuse's masks), the sounds and the icon. `tests/` has a simulated Newton.

## Building with NTK 1.6.4

1. **File > New Project**, then **Project > Settings**: Application Name `NewtonRuse`, Application Symbol `NewtonRuse:fstltna`, Platform `Newton 2.1`.
2. Add `NewtonRuse.f` to the project.
3. **File > New Layout**, draw one plain **clView**, save it as `NewtonRuse.lyt`, add it and mark it as the main layout. Keep `NewtonRuse.f` above it.
4. Give the clView an **afterScript** slot:

   ```
   foreach slot, val in kNrBase do thisView.(slot) := val;
   ```

5. For the icon, copy `icon/NewtonRuse Icons` with its `.rsrc` and `.finf` entries into the BasiliskII shared folder and add it to the project.
6. **Project > Build Package**.

## Building without NTK

Build [tntk](https://github.com/ekoeppen/tntk) with `pkg/newt0-fixes.patch` applied, as in NewtonGo's README, then:

    python3 pkg/build.py ../tntk/build/tntk ../tntk/examples/native

## What's been tested

`python3 tests/test_game.py` runs in a simulated Newton. It checks every duel and thousands of moves against a second copy of the rules, plays whole games with the pen, and checks that hidden masks never reach the screen or the computer player. With `-p` it tests the compiled package.

In Einstein, it has been run and works well.

**Not tested yet:** a real Newton (including its speed and sound), and building in NTK.

## License

GPL v3, see `LICENSE`. (C) 2026 Marisa Giancarla
