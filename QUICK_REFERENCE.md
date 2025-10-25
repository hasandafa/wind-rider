# ⚡ WindRider Quick Reference

Quick command reference for common operations.

---

## 📦 Installation

```bash
git clone https://github.com/yourusername/wind-rider.git
cd wind-rider
python -m venv venv
.\venv\Scripts\activate  # Windows
pip install -r requirements.txt
pip install stable-baselines3[extra]  # ⚠️ REQUIRED!
pip install -e .
```

---

## 🚀 Quick Commands

### Simulation
```bash
windrider-sim --inclination 90 --azimuth 0
windrider-sim --inclination 85 --azimuth 45
```

### Training
```bash
python scripts/train.py --timesteps 10000
python scripts/train.py --algorithm ppo --timesteps 20000
```

### Evaluation
```bash
python scripts/evaluate.py --model-path models/trained_agent.zip --n-episodes 10
```

### Results
```bash
python scripts/results.py
python scripts/results.py --show-all
python scripts/results.py --compare results/run1.json results/run2.json
```

### TensorBoard
```bash
tensorboard --logdir tensorboard_logs
```

---

## 📊 Timesteps Guide

| Steps  | Time    | Success Rate |
|--------|---------|--------------|
| 2k     | 6 min   | 0%           |
| 10k    | 30 min  | 20%          |
| 20k    | 1 hr    | 50%          |
| 50k    | 2.5 hrs | 70%          |

---

## 🐍 Python API

```python
from windrider.environment import RocketEnv
from stable_baselines3 import PPO

env = RocketEnv()
model = PPO("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=10000)
model.save("models/my_agent")

# Evaluate
obs, info = env.reset()
action, _ = model.predict(obs)
obs, reward, done, _, info = env.step(action)
print(f"Apogee: {info['apogee']:.1f}m")
```

---

**See [USAGE_GUIDE.md](docs/USAGE_GUIDE.md) for detailed instructions!**