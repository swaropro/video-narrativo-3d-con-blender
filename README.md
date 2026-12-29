# video-narrativo-3d-con-blender

Due corti verticali 3D (1080×1920, 24 fps) costruiti interamente in Python con Blender (`bpy`).

| Cartella | Video | Durata |
|---|---|---|
| `peso/` | **E se pesassi il DOPPIO ogni secondo?** – soggettiva, contatore che raddoppia, finale in loop | 32 s |
| `due_soli/` | **Il giorno dei due soli** – corto narrativo | vedi `COPIONE.md` |

`peso/` riusa come libreria i moduli e le texture di `due_soli/` (`scena.py`, `nodi.py`, `figure.py`, `wfc.py`, `montaggio.py`, `tex/`).

## Requisiti
Python con `bpy` 5.3, `numpy`, `scipy`, `opencv-python`, `pillow`, più `ffmpeg`.
Gli script usano percorsi assoluti a partire da `/home/user/video-narrativo-3d-con-blender`: altrove vanno sostituiti.

## Rifare `peso/`
```bash
cd peso
for s in strada metro grotta lava nucleo buco; do python3 a_$s.py; done   # costruisce le scene in scene/
./lancia.sh buco lava metro grotta nucleo strada                          # rendering in fot/ (circa 3 ore su 4 core, riprende da dove si ferma)
python3 suono.py                                                          # musica, effetti e mix (mix.wav)
./finale.sh                                                               # scritte, transizioni e PESO_DOPPIO.mp4
```
`film.py prova 3.5,12,26` compone alcuni istanti in `prove/foglio.png` (creare prima la cartella `prove/`).

## Rifare `due_soli/`
I dati del terreno (`dati/monti.npz`) non sono salvati: si rigenerano con `erosione.py`.

## Cosa non è nel repository
Fotogrammi, scene `.blend`, video finiti, file `.wav` e anteprime di voci: sono prodotti degli script o materiale di terzi.
Le voci e gli effetti in `peso/voci/` e `due_soli/audio/` sono generati con ElevenLabs; le texture in `due_soli/tex/` vengono da Poly Haven (CC0).
