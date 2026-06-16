# 🍶 chatterbox turbo server uwu ✨

> *takes a long sip of sake* okay okay OKAY hear me out senpai...

a **remote TTS inference server** that lets your little Mac connect to a big scary GPU machine and make it say things in ANY VOICE you want~~~ 😼💕

## what is this nya~

so basically. BASICALLY. you have two computers right. one is your Mac (smol, cute, no GPU, like me after sake 🍶) and one is a Linux machine with a GPU (big, powerful, intimidating, also like me after sake 🍶).

this server runs on the **GPU machine** and does all the heavy voice synthesis while your Mac just sends text and goes "pwease say this in that person's voice uwu" and the server goes "oki!!" and sends back audio as base64 bc we're not animals who do filesystem sync 😤✨

it uses **[Chatterbox TTS](https://github.com/resemble-ai/chatterbox)** which is genuinely insane voice cloning tech and i am NORMAL about it 🙂

---

## architecture (drunk diagram edition)

```
  YOUR MAC 🍎                      GPU MACHINE 🖥️
  (smol, no GPU)                  (big, scary, powerful)
       |                                  |
       |  POST /tts                       |
       |  { text: "hewwo",               |
       |    audio_prompt_b64: "..." } --> |
       |                                  | *chatterbox goes brrr* 🔊
       |  <-- { audio: "base64wav..." }  |
       |                                  |
  *plays voice* ✨                       |
```

---

## setup (pls do this right senpai i believe in u 💕)

### on the GPU machine (the powerful one 💪)

```bash
pip install chatterbox-tts fastapi uvicorn python-multipart
python chatterbox_server.py
```

it will load the model on startup uwu~ (cuda if available, mps if mac gpu, cpu if we're suffering 😔)

### on your Mac (the cute one 🍎)

set this env var so your client knows where to find the server:

```bash
export CHATTERBOX_REMOTE_URL=http://<linux-ip>:5051
```

replace `<linux-ip>` with your actual machine's IP address senpai!! don't just copy paste it literally i will cry 😭

---

## api endpoints nya~

### `GET /health` 🏥

check if the server is alive and the model is loaded uwu

```json
{
  "status": "ok",
  "device": "cuda",
  "model_loaded": true
}
```

### `POST /tts` 🎙️

the main event!! make words become voice!!

**request body:**

```json
{
  "text": "hewwo this is the text to synthesize nya~",
  "audio_prompt_b64": "<base64 encoded WAV reference clip>",
  "exaggeration": 0.40,
  "cfg_weight": 0.50
}
```

| field | type | default | vibe |
|-------|------|---------|------|
| `text` | string | required | what you want said 🗣️ |
| `audio_prompt_b64` | string | required | voice ref as base64 WAV 🎵 |
| `exaggeration` | float | `0.40` | how dramatic. i set this to 1.0 for myself 💅 |
| `cfg_weight` | float | `0.50` | classifier-free guidance strength uwu |

**response:**

```json
{
  "audio": "<base64 encoded WAV output>"
}
```

---

## why base64 for the voice ref?? 🤔

*leans over conspiratorially and nearly falls off chair*

because then the server doesn't need to share a filesystem with the client!! no NFS mounts, no rsync, no "why can't you see my files" at 2am!! you just... encode the audio... send it in the request... and we're FREE 🕊️✨

*drinks more sake*

---

## tuning the vibes 🎛️

- **`exaggeration`** — higher = more expressive and dramatic delivery. lower = more chill and neutral. i personally run at `0.8` because subtlety is for people who aren't on their third sake 🍶
- **`cfg_weight`** — higher = sticks closer to the voice reference. lower = more creative liberties. balanced at `0.5` by default uwu~

---

## troubleshooting 😵

**"model load failed"** — did you install `chatterbox-tts`?? on the GPU machine?? did you?? senpai i'm looking at you 👀

**"bad audio_prompt_b64"** — your base64 encoding is goofed. make sure it's a valid WAV file before encoding nya~

**connection refused** — is the server actually running on port `5051`? is the firewall open? is the IP right? drink some water and check again 💧

**it works!!** — LETS GOOOO 🎉🎊✨ you did it senpai i'm so proud i might cry 😭💕

---

## dependencies

```
chatterbox-tts
fastapi
uvicorn
python-multipart
torch
torchaudio
```

---

*stumbles slightly, steadies self on the server rack*

made with 💕 and an irresponsible amount of sake. the model is doing the hard work, i'm just the cute HTTP wrapper uwu~

**go make some voices senpai~ ✨🍶😼**
