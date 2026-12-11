<p align="center"><img src="game/Assets/Resources/UI/logo.png" width="560" alt="Legal Tenderizer 2: Mint Condition"></p>

Two years ago, Nickel and Gus fed a billion bundles of cash to a shredder and got caught. Now they're back, starting in the evidence room where the police keep the money they confiscated. After that come an armored-car depot, a casino count room, the Mint's printing floor and the Reserve underneath it. That's five vaults with nearly 4 trillion bundles between them, and Gus is still hungry.

**[Play it in your browser](https://nearbycoder.github.io/legal-tenderizer-2/#play)** · **[Download it for Windows, Mac, Linux or Android](https://github.com/nearbycoder/legal-tenderizer-2/releases/latest)** · **[Watch the trailer](https://nearbycoder.github.io/legal-tenderizer-2/#trailer)**

It's free and open source. If you enjoy it, you can [buy me a coffee](https://buymeacoffee.com/nearbycoder).

The first game recreated the mechanics of *Shred a Billion*. This one builds on them with its own vaults, art, text, voices and sound, and has no connection to the makers of that game.

## What's new

- **Five vaults instead of one.** Each has its own building, money, music, events, collectibles and a finale. A freight lift takes you and Gus down to the next one.
- **Four ways to clear the cash:**
  - **Paws:** your hands, a pail, a shovel, a vacuum and the new Money Cannon.
  - **Wheels:** the Dozer, which grows into the Harvester.
  - **Claw:** a claw on a ceiling gantry that you steer with a remote.
  - **Crew:** Magpie drones, hired critters and conveyor belts. The crew keeps working while you play somewhere else, and while the game is closed.
- **About 5 times more to unlock:**
  - 188 upgrades (978 levels) in 20 categories
  - a skill tree for each category
  - five forms for Gus
  - seven crew members to hire and level up
  - Old Dime's Black Market
  - a board of short contracts to take on
  - 45 finds, 24 hats and 137 achievements
- **A full cast:**
  - Nickel
  - Gus
  - Penny, Nickel's niece and an inventor
  - Old Dime, an opossum and an old fence
  - Sheriff Hoyt, heard over the radio
  - AUDIT, the Mint's polite and furious AI
  - the rest of the crew
  
  Every one of them is voiced.
- **Graphics levels on computers:** Auto, Low, Medium, High and Ultra, under **Settings > Picture**. On Auto the game picks a level and adjusts it to keep up with your screen, up to 120 frames a second. Retina and 4K screens are drawn at a lower resolution and rebuilt to full size by Unity's STP upscaler (by AMD FSR on Windows, and on Low). See `docs/DESIGN.md`.

## Controls

The game shows the right buttons for a keyboard, an Xbox controller or a touch screen, and you can switch at any time.

| Action | Keyboard and mouse | Controller |
| --- | --- | --- |
| Walk, jump, run | W A S D, Space, Shift | Left stick, A, push the stick all the way |
| Grab cash, use a tool, feed Gus | Left mouse button | Right trigger |
| The tool's special move, Dozer nitro | Right mouse button | Left trigger |
| Talk, open, get in or out of the Dozer | E | X |
| Crouch | Ctrl or C | B |
| Switch tool (Paws, Pail, Shovel, Vacuum, Cannon, Claw Remote, Whistle) | 1 to 7, or the mouse wheel | Bumpers |
| Upgrades | Tab | Y |
| Knacks, ledger | Q, I | D-pad up, D-pad right |
| Pause and settings | Esc | Menu |
| Navigate menus, select, go back | Arrow keys, Enter, Esc | D-pad or left stick, A, B |

To use the claw, hold the Claw Remote, point at the pile and click: the claw drops there and carries what it grabs to Gus. To send the Magpies somewhere, hold the right mouse button with the Whistle and let go. The game saves by itself.

## Change the game

You need [Unity 6000.3.29f1](https://unity.com/releases/editor/archive). Open the `game` folder in Unity Hub, open `Assets/Scenes/Game.unity` and press Play. Each vault is its own scene, from `Game.unity` to `Game_W5.unity`. The **Legal Tenderizer** menu builds each version.

To change a model you also need [Blender 5](https://www.blender.org/download/). Every model is made by a Python script:

```sh
blender -b --factory-startup -P art/blender/gus.py
```

Then choose **Legal Tenderizer > Build Game Scene** in Unity. This rebuilds all five vault scenes, so edits made to the scene by hand are lost.

| Where | What |
| --- | --- |
| `game/Assets/Scripts/Pile` | Every bundle of cash: where it is, how it slides and how it is drawn |
| `game/Assets/Scripts/Core/Content*.cs`, `Crew.cs` | Every upgrade, knack, crew member, perk, achievement, hat and find |
| `game/Assets/Scripts/Core/Story.cs` | Every vault's story, tasks and dialogue |
| `game/Assets/Editor/EconomySim.cs` | Simulates a whole playthrough and sets every price |
| `game/Assets/Scripts/Dev` | The robot that plays the whole game, and the rig that filmed the trailer |
| `art/` | Scripts for the models, textures, icons, voices, sound and trailer |
| `site/` | The website |

[docs/DESIGN.md](docs/DESIGN.md) explains how it fits together, and [docs/SEQUEL.md](docs/SEQUEL.md) covers what the sequel added.

## Release a version

Push a tag such as `v1.1` and GitHub builds every version into a draft release. Those builds don't have the recorded soundtrack, which isn't in the repository, so build on a computer that has it to include it. A Mac version built on a Mac also runs faster: it compiles the game's code ahead of time with IL2CPP, which needs the Xcode command-line tools. GitHub builds the Mac version on Linux, where it runs on Mono. Unity needs a license to build, so add these secrets under **Settings > Secrets and variables > Actions**.

- `UNITY_LICENSE`: the text inside your `Unity_lic.ulf` file. The [GameCI guide](https://game.ci/docs/github/activation) shows how to get one for free.
- `UNITY_EMAIL` and `UNITY_PASSWORD`: your Unity account.

### iPhone and iPad

**Legal Tenderizer > Build > iPhone and iPad** makes an Xcode project in `Builds/iOS`. From the command line, set `LT_TEAM` to your Apple team ID and `LT_BUILD` to a new build number first:

```sh
LT_TEAM=ABCDE12345 LT_BUILD=2 Unity -batchmode -quit -buildTarget iOS -projectPath game -executeMethod LT.EditorTools.Builder.Ios
```

Archive it in Xcode and upload it to TestFlight from the Organizer. Set `LT_SIM=1` to build for the simulator instead. Phones get their own graphics level, chosen in `Core/Lite.cs`, and the same applies to phones in a browser.

### Android

**Legal Tenderizer > Build > Android** makes `Builds/Android/LegalTenderizer2.apk`. Set `LT_BUILD` to a higher number for each release so phones accept it as an update. To sign it with your own key instead of Unity's debug key, also set `LT_KEYSTORE`, `LT_KEY_ALIAS` and `LT_KEYSTORE_PASS`:

```sh
LT_BUILD=2 LT_KEYSTORE=~/keys/lt.keystore LT_KEY_ALIAS=lt LT_KEYSTORE_PASS=... Unity -batchmode -quit -buildTarget Android -projectPath game -executeMethod LT.EditorTools.Builder.Android
```

Upload it to the release as `LegalTenderizer2-Android.apk`, the name the website links to. Keep the key safe: Android only installs an update signed with the same key.

### Sign the Mac version

You need a **Developer ID Application** certificate, the Xcode command-line tools and [uv](https://docs.astral.sh/uv/). Extract `mac.tar` from the draft release, or build the app yourself, then run:

```sh
export MAC_SIGN_IDENTITY='Developer ID Application: Your Name (TEAMID)'
bash macos/release.sh 'Builds/LegalTenderizer2.app' build/release --keychain-profile YOUR_PROFILE
```

`--keychain-profile` is the Apple sign-in you saved with `xcrun notarytool store-credentials`. Without it the game is signed but not notarized, and Macs warn people the first time they open it.

## License

The code is under the [MIT license](LICENSE). The models, textures, pictures and the music in `game/Assets/Resources/Audio` are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), so you can use them anywhere if you credit Legal Tenderizer 2. Some things have their own terms:

- **The recorded soundtrack** was made with [ElevenLabs](https://elevenlabs.io/terms-of-use), which allows it in the game but not as separate files, so it isn't in this repository. Without it the game plays simpler tracks. `art/audio/score2.py` can record a new one.
- **Voices and sound effects** were made with [ElevenLabs](https://elevenlabs.io/terms-of-use). Use them in this game and versions of it, not as a separate sound library.
- **The logo, icon and poster** in `art/logo` were drawn by an image generator from pictures of the game.
- **Fonts and icons**: Lilita One, Nunito, Londrina Solid and Cabin are under the [Open Font License](https://openfontlicense.org), and most icons are [Phosphor](https://phosphoricons.com) (MIT).

Created in [T3 Code](https://t3.codes).
