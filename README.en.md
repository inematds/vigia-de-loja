# Vigia de Loja

[![Vigia de Loja: Get an alert when someone takes an item, hides it, and leaves without paying. Version 1: simulated store](guia/assets/banner-en.jpg)](https://inematds.github.io/vigia-de-loja/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## What it is

While you’re helping customers, someone could take an item, hide it, and leave without paying. Vigia de Loja is a free kit
for small store owners. It tracks gestures, links them in sequence (hand at the shelf, hand close to the body, leaving
without stopping at checkout), and raises an alert for someone to review. **This version runs in a simulated store with
drawn figures.** The camera integration is implemented but hasn’t been tested with real footage. All you need to run the
simulation is Python 3.10 or later.

## 📖 User guide

Complete guide in plain language: **https://inematds.github.io/vigia-de-loja/guia/en/**

Build it from scratch: [PLAYBOOK.md](PLAYBOOK.md) (in Portuguese)

## Get started without coding

Open Claude Code or Codex in a folder of your own and paste this:

```text
Read the repository at https://github.com/inematds/vigia-de-loja (start with the README). Explain in plain language what Vigia de Loja does today, what it still simulates, and what it gets wrong. Don’t install or change anything until I say yes. Once I say yes, download the kit into a folder of my own, run the tests, show me that they passed, and open the simulated store dashboard in my browser. Then ask me how my store is laid out (where the shelves, checkout, exit, and staff area are), make a copy of the store configuration file, and draw my zones in it. Don’t download an AI model, turn on a camera, or use a paid service unless I ask. Always remember: an alert is a request for review, not an accusation.
```

## Responsible use and privacy

- **An alert is not an accusation.** It means three gestures happened in sequence. A person reviews the footage before
  approaching anyone. The program must never block, report, or expose anyone on its own.
- **No facial recognition.** Each person is assigned a tracking number that has no link to previous visits.
- **No profiling by appearance.** Clothing, skin color, age, and gender play no part in any rule. The system recognizes
  staff when they step into the staff zone, regardless of what they wear.
- **No stored images.** The log contains only text: the time, gestures, score, and reviewer’s response. The dashboard
  shows drawn figures.
- **Retention period.** Each alert is deleted after `guardar_dias` days (7 in the kit). Cleanup runs when the dashboard
  opens, every hour, and whenever a new alert is raised. If the program is off, cleanup waits until the next time the
  dashboard opens or someone runs `limpar`.
- **Camera notice.** Put a visible sign at the entrance and explain what the camera is used for.
- **LGPD.** Images and movements of people are personal data. Before using a camera, confirm the purpose, retention
  period, who has access, and how to handle requests for information with whoever handles legal matters for the store.
  [Text of the law](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm).

## What it gets wrong

- **False alert:** Someone handles an item on the shelf, leaves it there, and puts their own phone in their pocket. The
  gestures look the same. This case is part of the simulation (`celular_no_bolso`), and a test keeps that behavior
  documented.
- Holding an item against the chest or crossing one’s arms right after touching the shelf can also raise a false alert.
- **What it misses:** A hand hidden behind someone else, an item placed in a bag or cart, someone who leaves the frame
  and returns with a different tracking number, someone who stops at checkout and pays for only some of their items,
  and a customer who steps into the staff area.
- **Stale signal:** The score drops by half every 5 minutes. If someone hides an item and takes more than about four and
  a half minutes to leave, no alert is raised. The setting is `meia_vida`.
- **Real camera:** No testing so far. There’s no accuracy rate. The numbers below measure only how the rules perform
  with simulated figures.

| Body keypoint tracking (simulation) | Expected result |
|---|---|
| Good (1 px jitter, 3% of keypoints missing) | 1,600 out of 1,600 |
| Fair (2 px jitter, 5% missing) | 1,584 out of 1,600 |
| Poor (3 px jitter, 10% missing) | 1,456 out of 1,600 |

Measured on December 16, 2026, with `python3 -m vigia medir`: 8 cases, 200 runs each. “Expected” includes the known false
alert.

---

## Technical setup

### Prerequisites

- Python 3.10 or later. No libraries to install.
- Tested on Linux with Python 3.12 on December 16, 2026.

### Download, test, and open

```bash
git clone https://github.com/inematds/vigia-de-loja.git
cd vigia-de-loja
python3 -m unittest            # Ran 30 tests ... OK
python3 -m vigia simular       # 8 de 8 casos com o resultado esperado
python3 -m vigia painel        # abra http://127.0.0.1:8765
```

### Commands

| Command | What it does |
|---|---|
| `python3 -m vigia simular [caso]` | Runs the cases in the terminal, one gesture at a time |
| `python3 -m vigia medir` | Deliberately degrades keypoint tracking and counts how often the rules produce the expected result |
| `python3 -m vigia painel [--porta N]` | Opens a local dashboard with the simulation |
| `python3 -m vigia limpar` | Immediately deletes alerts past their retention period |
| `python3 -m vigia camera --fonte X --modelo Y` | Uses a camera or video source. **Untested with real footage.** |

`--loja arquivo.json` and `--dados arquivo.jsonl` go before the command: `python3 -m vigia --loja minha.json painel`.

### How it works under the hood

```text
detector (simulation or camera) -> Frame(t, people: id, bounding box, body keypoints)
   -> rules (zones + gestures + score) -> events -> log (text with a retention period) -> dashboard (human review)
```

| File | What it does |
|---|---|
| `loja.json` | Stores the screen size, zones, rule settings, and retention period |
| `vigia/tipos.py` | Defines the interface between the detector and the rules |
| `vigia/loja.py` | Reads `loja.json`, explains configuration errors, and lists all settings |
| `vigia/regras.py` | Handles the gesture sequence, score decay, and levels without using files, the network, or a clock |
| `vigia/simulacao.py` | Draws the simulated store and runs the 8 cases, providing only the data a camera would provide |
| `vigia/detector.py` | Provides the Ultralytics adapter (pose + ByteTrack) and imports it only when needed |
| `vigia/registro.py` | Logs alerts as text and deletes them automatically |
| `vigia/painel.py`, `painel.html` | Provide the local server and dashboard |
| `tests/test_vigia.py` | Contains the tests |

Going to the shelf sets the score to 20, bringing a hand close to the body raises it to 65, and leaving without stopping
at checkout adds 35. A score of 50 or higher marks the sequence as `SUSPEITO`. `ALERTA` requires all three gestures and a
score of at least 70. Spending 3 seconds at checkout or putting the item back resets the score to zero.

### Camera (next step)

The adapter requires the `ultralytics` library and a pose model file. **The kit leaves installation and downloads to
you.** If the model file is missing, the kit stops and explains why. Before using the camera, read the Ultralytics
license (AGPL-3.0 or commercial), redraw the zones in `loja.json` over your camera image, set `tela` to match the video’s
aspect ratio, and make sure the video runs at at least 4 frames per second. You can use another detector as long as it
provides `.simulacao` and `.quadros()`.

### Tests

The 30 tests cover the 8 cases with 50 different jitter patterns each, staff without a staff zone (which must trigger an
alert), stale scores, a stalled camera, the retention period, image-free logging, the dashboard rejecting requests from
other sites, and verifying that no model is loaded.

## The process from start to finish

1. 🧠 **Mark the store zones** in `loja.json`. The simulation already comes with zones configured.
2. ⚙️ **Test the rules** with `python3 -m unittest` and `python3 -m vigia simular`.
3. ⚙️ **Open the dashboard** with `python3 -m vigia painel`. The detector supplies the keypoints, the rules calculate the score, and the alert enters the queue.
4. 🧠 **Review the alert** by checking the footage from the time it was raised and selecting “Nada de errado” or “Merece atenção.”
5. ⚙️ **Delete expired alerts.** Cleanup runs automatically while the dashboard is open. If it stays closed, schedule `python3 -m vigia limpar`.
6. 🧠 **Update the guide.** Edit the Portuguese text, run it through the translator, and update `guia/`, `guia/en/`, and `guia/es/` in the same commit.
7. 🧠 **Next step.** Approve the pose model, test with footage you have permission to use, and then consider using a real camera.