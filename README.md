# 🚀 WindRider: Rocket Launch Optimization with Reinforcement Learning

**Optimize rocket launch parameters using AI to hit target apogee and minimize landing distance under varying wind conditions.**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![RocketPy](https://img.shields.io/badge/RocketPy-1.2.2-orange.svg)](https://github.com/RocketPy-Team/RocketPy)
[![Stable Baselines3](https://img.shields.io/badge/SB3-2.7.0-green.svg)](https://github.com/DLR-RM/stable-baselines3)

## 🎯 Overview

WindRider trains AI agents to optimize rocket launch parameters using reinforcement learning. The AI learns to adjust launch inclination and azimuth to hit target altitude while minimizing landing distance under varying wind conditions.

---

## 🛠️ Installation

### Prerequisites
- Python 3.11+
- pip
- Git

### Setup

```bash
# 1. Clone repository
git clone https://github.com/yourusername/wind-rider.git
cd wind-rider

# 2. Create virtual environment
python -m venv venv

# Windows
.\venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install Stable-Baselines3 with extras (REQUIRED!)
pip install stable-baselines3[extra]

# 5. Install WindRider package
pip install -e .

# 6. Verify installation
windrider-sim --inclination 90 --azimuth 0
```

**⚠️ Important:** The `stable-baselines3[extra]` installation is required for:
- Progress bars (tqdm, rich)
- Visualization tools
- Full functionality

---

## 🚀 Quick Start

### 1. Run Quick Simulation
```bash
windrider-sim --inclination 90 --azimuth 0
```

### 2. Train AI Agent
```bash
# Quick training (10k steps, ~30 min)
python scripts/train.py --timesteps 10000

# Longer training (better results)
python scripts/train.py --timesteps 50000
```

### 3. Evaluate Model
```bash
# Run evaluation
python scripts/evaluate.py --model-path models/trained_agent.zip --n-episodes 10

# View results
python scripts/results.py
```

### 4. View Training Progress
```bash
tensorboard --logdir tensorboard_logs
# Open: http://localhost:6006
```

---

## 📖 Usage

### Command-Line Tools

```bash
# Quick simulation
windrider-sim --inclination 85 --azimuth 45

# Training
python scripts/train.py --timesteps 10000 --algorithm ppo

# Evaluation
python scripts/evaluate.py --model-path models/trained_agent.zip --n-episodes 10

# Results display
python scripts/results.py
python scripts/results.py --show-all
python scripts/results.py --compare results/run1.json results/run2.json
```

### Python API

```python
from windrider.environment import RocketEnv
from stable_baselines3 import PPO

# Create environment
env = RocketEnv(weather_mode='synthetic')

# Train
model = PPO("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=10000)
model.save("models/my_agent")

# Evaluate
obs, info = env.reset()
action, _ = model.predict(obs, deterministic=True)
obs, reward, done, truncated, info = env.step(action)

print(f"Apogee: {info['apogee']:.1f}m")
```

---

## 📁 Project Structure

```
wind-rider/
├── windrider/              # Core package
├── agents/                 # RL agents
├── scripts/                # CLI scripts
│   ├── quick_sim.py
│   ├── train.py
│   ├── evaluate.py
│   └── results.py         # NEW: Results display
├── notebooks/              # Jupyter tutorials
├── data/                   # RocketPy data (motors, rockets, weather)
├── models/                 # Trained models
├── results/                # Evaluation results
└── docs/                   # Documentation
```

---

## 📚 Documentation

- **[Usage Guide](docs/USAGE_GUIDE.md)** - Complete usage instructions
- **[Quick Reference](docs/QUICK_REFERENCE.md)** - Command cheatsheet
- **[Notebooks](notebooks/)** - Interactive tutorials

### Jupyter Notebooks

1. `01_explore_rocketpy.ipynb` - RocketPy introduction
2. `02_environment_test.ipynb` - Environment testing
3. `03_baseline_analysis.ipynb` - Baseline performance
4. `04_control_systems.ipynb` - Control systems
5. `05_stability_analysis.ipynb` - Stability verification
6. `06_training_visualization.ipynb` - Training progress
7. `07_results_dashboard.ipynb` - Results analysis

---

## 📊 Expected Results

| Steps | Success Rate | Apogee | Landing | Reward |
|-------|--------------|--------|---------|--------|
| 0     | 0%           | 4,737m | Random  | -0.29  |
| 2k    | 0%           | 4,467m | 2,908m  | -0.21  |
| 10k   | 20%          | 3,800m | 1,500m  | -0.05  |
| 50k   | 70%          | 3,100m | 400m    | +0.30  |

---

## 📝 License

MIT License - see [LICENSE](LICENSE)

---

## 🙏 Acknowledgments

- [RocketPy Team](https://github.com/RocketPy-Team/RocketPy)
- [Stable-Baselines3](https://github.com/DLR-RM/stable-baselines3)
- [Gymnasium](https://gymnasium.farama.org/)

---

**Happy Launching! 🚀**