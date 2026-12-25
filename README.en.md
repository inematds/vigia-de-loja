# Vigia de Loja

[![Vigia de Loja: Get an alert when someone takes an item, hides it, and leaves without paying. Version 1: simulated store](guia/assets/banner-en.jpg)](https://inematds.github.io/vigia-de-loja/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

While you're helping customers, someone could take an item, hide it, and leave without paying. Vigia de Loja is a free kit for small store owners. It tracks gestures, connects them in sequence (a hand reaching toward a shelf, a hand moving close to the body, and an exit without stopping at the checkout), and raises an alert for someone to review. **This version runs in a simulated store with animated figures.** The camera integration has been written and still needs testing with real footage. The simulation runs on Python 3.10 or later.

## 📖 User guide

The full guide explains how to use the kit in plain language. **https://inematds.github.io/vigia-de-loja/guia/en/**

To build it from scratch, see [PLAYBOOK.md](PLAYBOOK.md) (in Portuguese).

## Getting started without coding

You'll need a computer with [Claude Code](https://code.claude.com/docs/en/setup) or [Codex](https://developers.openai.com/codex/cli). Either may require a paid subscription. Open one of them in a folder of your choice and paste the following:

```text
Read the repository at https://github.com/inematds/vigia-de-loja (start with the README). Explain in plain language what Vigia de Loja does today, what is still simulated, and what it gets wrong. Don't install or change anything until I say yes. Once I say yes, download the kit into a folder of my choice, run the tests, show me that they passed, and open the simulated store dashboard in my browser. Walk me through all 8 scenarios and explain why each one produced Normal or Alert. Don't download an AI model, turn on a camera, or use a paid service unless I ask. Always treat an alert as a request for review and avoid treating it as an accusation.
```

## Responsible use and privacy

- **An alert is not an accusation.** It signals that three gestures happened in sequence. A person reviews the recording before approaching anyone. The program must never block, report, or expose anyone on its own.
- **No facial recognition.** The system assigns each person a tracking ID with no link to previous visits.
- **No profiling based on appearance.** Clothing, skin color, age, and gender play no role in the rules. The system identifies staff by whether they enter the staff zone, not by their uniform.
- **No stored images.** The log stores the time, gestures, score, and reviewer's response as text. The dashboard shows animated figures.
- **Retention period.** Each alert is deleted after `guardar_dias` (7 days in the kit). Cleanup runs when you open the dashboard, every hour, and whenever a new alert is raised. If the program is off, cleanup waits until the next time you open the dashboard or run `limpar`.
- **Camera notice.** Post a visible sign at the entrance explaining what the camera is used for.
- **LGPD (Brazil's data protection law).** Images and movements of people are personal data. Before using a camera, confirm the purpose, retention period, who has access, and how to handle requests for information with whoever handles legal matters for the store. [Text of the law](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm).

## What it gets wrong

- **False alert.** Someone reaches toward the shelf, leaves the item there, and puts their own phone in their pocket. The gestures look the same. The simulation includes this scenario (`celular_no_bolso`), and a test keeps the behavior documented.
- Holding an item against the chest or crossing one's arms right after touching the shelf can also trigger a false alert.
- **Missed cases.** The system misses a hand hidden behind someone, an item placed in a bag or cart, someone who leaves the frame and returns with a different tracking ID, someone who stops at the checkout and pays for only some items, and a customer who steps into the staff zone.
- **Score decay.** The score drops by half every 5 minutes. Someone who hides an item and takes more than about 4½ minutes to leave won't trigger an alert. The setting is `meia_vida`.
- **Real camera.** The camera integration still needs testing. There is no accuracy rate for real footage. The figures below measure how the rules perform in the simulation with animated figures.

| Body keypoint readings (simulation) | Expected result |
|---|---|
| Good (1 px of jitter, 3% of keypoints missing) | 1,600 out of 1,600 |
| Fair (2 px of jitter, 5% missing) | 1,584 out of 1,600 |
| Poor (3 px of jitter, 10% missing) | 1,456 out of 1,600 |

Measured on December 16, 2026, with `python3 -m vigia medir` across 8 scenarios with 200 runs each. “Expected” includes the known false alert.

## How much it costs

The guide and the kit are free, and the simulated store runs on your computer with no usage fees. For the AI to install it for you, you need Claude Code or Codex, which may require a paid subscription: check the price on the official website. If you use the terminal, all you need is Python.

- **🧠 AI:** Claude Code or Codex reads the kit, installs it with your permission, and explains the scenes. This uses up your plan's limit.
- **⚙️ Software, no AI:** The simulated store, the rules, the dashboard, the alerts, and the tests run on your computer, with Python only. They don't use any AI.

## What’s in the kit

This kit helps you see, in a simulated store, how a program connects the gestures of taking an item, hiding it, and leaving without going through checkout, then calls a person to review. Here’s what you get:

**The main parts**

- **[Gesture rules](vigia/regras.py)**: connect a hand at the shelf, a hand close to the body, and leaving without going through checkout; all three, with a high score, trigger the alert.
- **[Store dashboard](vigia/painel.html)**: shows the store layout, the figures, the sequence of gestures, the alert score, and the queue for review in your browser.
- **[Simulated store with 8 scenes](vigia/simulacao.py)**: shows figures that pay, put the item back, or hide it, and includes a known false alert.
- **[Alert log](vigia/registro.py)**: keeps the time, gestures, score, and your response, with no image or name, and deletes each alert after the retention period.
- **[Store file](loja.json)**: defines the store layout zones (shelves, checkout, exit, and staff area), the rule settings, and how many days records are kept.

**What's included**

- **[Playbook with ready-made prompts (in Portuguese)](PLAYBOOK.md)**: teaches you to build the project from scratch, in 7 steps, with text to paste into the AI and a check at each step.
- **[Rules meter](vigia/__main__.py)**: deliberately degrades the tracking of the figures and counts how many scenes still give the expected result.
- **[31 automated tests](tests/test_vigia.py)**: check the 8 scenes, the score, the retention period, the image-free log, and that the dashboard is closed to other sites.
- **[Camera connection (untested)](vigia/detector.py)**: includes the code that would read a camera or video; it still needs to be tested with real footage and requires separate programs.

---

## Technical installation

### Prerequisites

- Python 3.10 or later. No additional libraries are required.
- Tested on Linux with Python 3.12 on December 16, 2026.

### Download, test, and open

```bash
git clone https://github.com/inematds/vigia-de-loja.git
cd vigia-de-loja
python3 -m unittest            # Ran 31 tests ... OK
python3 -m vigia simular       # 8 de 8 casos com o resultado esperado
python3 -m vigia painel        # abra http://127.0.0.1:8765
```

### Commands

| Command | What it does |
|---|---|
| `python3 -m vigia simular [caso]` | Runs the scenarios in the terminal, one gesture at a time |
| `python3 -m vigia medir` | Deliberately degrades the keypoint readings and counts how often the rules produce the expected result |
| `python3 -m vigia painel [--porta N]` | Opens the local dashboard with the simulation |
| `python3 -m vigia limpar` | Immediately deletes records past their retention period |
| `python3 -m vigia camera --fonte X --modelo Y` | Uses a camera or video file. **Still needs testing with real footage.** |

The simulation requires the sample floor plan because the animated figures follow fixed paths. If you change the zones, the commands stop and explain why. You can freely change settings in `regras`. Place `--loja arquivo.json` and `--dados arquivo.jsonl` before the command, as in `python3 -m vigia --loja ajustes.json painel`.

### How it works internally

```text
detector (simulation or camera) -> Quadro(t, people: id, bounding box, body keypoints)
   -> rules (zones + gestures + score) -> events -> log (text, with retention period) -> dashboard (human review)
```

| File | Purpose |
|---|---|
| `loja.json` | Screen dimensions, zones, rule settings, and retention period |
| `vigia/tipos.py` | Defines the contract between the detector and the rules |
| `vigia/loja.py` | Reads `loja.json`, explains configuration errors, and lists all settings |
| `vigia/regras.py` | Handles the gesture sequence, score decay, and alert levels without accessing files, the network, or the clock |
| `vigia/simulacao.py` | Provides the simulated store layout and 8 scenarios, returning the same kind of data as a camera |
| `vigia/detector.py` | Ultralytics adapter (pose estimation + ByteTrack) with a deferred import |
| `vigia/registro.py` | Text alerts with automatic deletion |
| `vigia/painel.py`, `painel.html` | Local server and dashboard |
| `tests/test_vigia.py` | Test suite |

Reaching toward the shelf sets the score to 20. Moving a hand close to the body sets it to 65. Leaving without stopping at the checkout adds 35. A score of 50 or higher labels the gesture sequence `SUSPEITO`. `ALERTA` requires all three gestures and a score of at least 70. Spending 3 seconds at the checkout or returning the item resets the score to zero.

### Camera (next step)

The adapter requires the `ultralytics` library and a pose model file. **The kit does not install or download any of this.** If the model file is missing, the kit stops and explains why. Before using the adapter, read the Ultralytics license (AGPL-3.0 or commercial), redraw the zones in `loja.json` using your camera image, set `tela` to match the video's aspect ratio, and make sure you get at least 4 frames per second. You can use another detector as long as it provides `.simulacao` and `.quadros()`.

### Tests

The 31 tests cover the 8 scenarios with 50 jitter variations each, staff activity when the staff zone is absent (which must trigger an alert), score decay, a stalled camera, the retention period, image-free logging, the dashboard rejecting requests from other sites, and verification that no model is loaded.

## The process from start to finish

1. 🧠 **Set up zones in `loja.json`.** The sample floor plan is already included. Use your own store's zones in camera mode only.
2. ⚙️ **Test the rules.** Run `python3 -m unittest` and `python3 -m vigia simular`.
3. ⚙️ **Open the dashboard.** Run `python3 -m vigia painel`. The detector supplies the keypoints, the rules calculate the score, and the alert joins the queue.
4. 🧠 **Review the alert.** Watch the recording from the time of the alert and select “Nada de errado” or “Merece atenção”.
5. ⚙️ **Delete expired records.** Cleanup runs automatically while the dashboard is open. If it stays closed, schedule `python3 -m vigia limpar`.
6. 🧠 **Update the guide.** Edit the Portuguese text, run it through the translator, and update `guia/`, `guia/en/`, and `guia/es/` in the same commit.
7. 🧠 **Prepare for a real camera.** Approve the pose model and test with footage you have permission to use before discussing real camera use.