# 📖 WindRider Usage Guide

Comprehensive guide for using WindRider rocket launch optimization system.

---

## Table of Contents

1. [Installation](#installation)
2. [Quick Start](#quick-start)
3. [Command-Line Interface](#command-line-interface)
4. [Python API](#python-api)
5. [Training Guide](#training-guide)
6. [Evaluation](#evaluation)
7. [Results Analysis](#results-analysis)
8. [Advanced Usage](#advanced-usage)
9. [Troubleshooting](#troubleshooting)

---

## 1. Installation

### System Requirements

- **OS**: Windows 10/11, Linux, macOS
- **Python**: 3.11 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space

### Step-by-Step Installation

```bash
# 1. Clone repository
git clone https://github.com/yourusername/wind-rider.git
cd wind-rider

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 4. Install base requirements
pip install -r requirements.txt

# 5. Install Stable-Baselines3 with extras (CRITICAL!)
pip install stable-baselines3[extra]

# 6. Install WindRider package
pip install -e .

# 7. Verify installation
windrider-sim --inclination 90 --azimuth 0
```

### Why `stable-baselines3[extra]`?

The `[extra]` flag installs additional dependencies:
- **tqdm** & **rich**: Progress bars during training
- **matplotlib** & **opencv-python**: Visualization tools
- **ale-py** & **pygame**: Additional RL environments
- **pandas**: Data analysis

**Without `[extra]`, training will fail with import errors!**

---

## 2. Quick Start

### First Simulation

```bash
# Launch rocket with default parameters
windrider-sim --inclination 90 --azimuth 0
```

**Output:**
```
=== Simulation Results ===
Apogee: 4737.31 m
Landing distance: 0.00 m
Reward: -0.290
Success: False
```

**Interpretation:**
- **Apogee too high**: Target is 3,000m, got 4,737m
- **Reward negative**: Not meeting objectives
- **Success False**: Outside acceptable parameters

### Quick Training

```bash
# Train for 10,000 steps (~30 minutes)
python scripts/train.py --timesteps 10000

# Evaluate trained model
python scripts/evaluate.py --model-path models/trained_agent.zip --n-episodes 10

# View results
python scripts/results.py
```

---

## 3. Command-Line Interface

### 3.1 Quick Simulation

**Syntax:**
```bash
windrider-sim --inclination ANGLE --azimuth ANGLE
```

**Parameters:**
- `--inclination`: Vertical angle (0-90°)
- `--azimuth`: Horizontal direction (0-360°)

**Examples:**
```bash
# Straight up
windrider-sim --inclination 90 --azimuth 0

# Angled launch
windrider-sim --inclination 85 --azimuth 45

# Low angle
windrider-sim --inclination 75 --azimuth 180
```

### 3.2 Training

**Basic Training:**
```bash
python scripts/train.py --timesteps 10000
```

**Advanced Training:**
```bash
python scripts/train.py \
    --timesteps 50000 \
    --algorithm ppo \
    --learning-rate 0.0003 \
    --save-path models/my_model
```

**Parameters:**
- `--timesteps`: Number of training steps
- `--algorithm`: RL algorithm (ppo, dqn, a2c, sac)
- `--learning-rate`: Learning rate (default: 3e-4)
- `--save-path`: Model save location

**Training Time Estimates (CPU):**
- 2,048 steps: ~6 minutes
- 10,240 steps: ~30 minutes
- 20,480 steps: ~1 hour
- 51,200 steps: ~2.5 hours

### 3.3 Evaluation

**Basic Evaluation:**
```bash
python scripts/evaluate.py \
    --model-path models/trained_agent.zip \
    --n-episodes 10
```

**Advanced Evaluation:**
```bash
python scripts/evaluate.py \
    --model-path models/trained_agent.zip \
    --n-episodes 20 \
    --algorithm PPO
```

**Parameters:**
- `--model-path`: Path to trained model
- `--n-episodes`: Number of evaluation episodes
- `--algorithm`: Algorithm used (PPO, DQN, A2C, SAC)

### 3.4 Results Display

**Basic Results:**
```bash
python scripts/results.py
```

**Show All Episodes:**
```bash
python scripts/results.py --show-all
```

**Compare Multiple Runs:**
```bash
python scripts/results.py --compare results/run1.json results/run2.json
```

**Parameters:**
- `--file`: JSON file path (default: results/evaluation.json)
- `--show-all`: Display all episodes
- `--compare`: Compare multiple result files
- `--no-insights`: Skip performance insights

---

## 4. Python API

### 4.1 Basic Usage

```python
from windrider.environment import RocketEnv
from stable_baselines3 import PPO

# Create environment
env = RocketEnv()

# Train agent
model = PPO("MlpPolicy", env, verbose=1)
model.learn(total_timesteps=10000)

# Save model
model.save("models/my_agent")

# Evaluate
obs, info = env.reset()
done = False
total_reward = 0

while not done:
    action, _states = model.predict(obs, deterministic=True)
    obs, reward, terminated, truncated, info = env.step(action)
    done = terminated or truncated
    total_reward += reward

print(f"Total Reward: {total_reward:.3f}")
print(f"Apogee: {info['apogee']:.1f}m")
print(f"Landing: {info['landing_distance']:.1f}m")
```

### 4.2 Custom Environment Configuration

```python
from windrider.environment import RocketEnv

env = RocketEnv(
    # Weather mode
    weather_mode='synthetic',  # Options: 'synthetic', 'gfs', 'mixed'
    
    # Reward configuration
    reward_config={
        'type': 'weighted',
        'target_apogee': 3000,
        'max_landing_distance': 2500,
        'apogee_weight': 0.6,
        'landing_weight': 0.4,
    },
    
    # Rocket configuration
    motor_path='data/motors/cesaroni/Cesaroni_M1670.eng',
    drag_curves={
        'power_off': 'data/rockets/calisto/powerOffDragCurve.csv',
        'power_on': 'data/rockets/calisto/powerOnDragCurve.csv',
    }
)
```

### 4.3 Load and Use Trained Model

```python
from stable_baselines3 import PPO
from windrider.environment import RocketEnv

# Load model
model = PPO.load("models/trained_agent")

# Create environment
env = RocketEnv()

# Run single episode
obs, info = env.reset()
done = False

while not done:
    action, _ = model.predict(obs, deterministic=True)
    obs, reward, terminated, truncated, info = env.step(action)
    done = terminated or truncated

# Print results
print(f"Inclination: {info.get('inclination', 0):.1f}°")
print(f"Azimuth: {info.get('azimuth', 0):.1f}°")
print(f"Apogee: {info['apogee']:.1f}m")
print(f"Landing: {info['landing_distance']:.1f}m")
print(f"Success: {info.get('success', False)}")
```

---

## 5. Training Guide

### 5.1 Training Progression

| Steps | Time | Expected Performance |
|-------|------|---------------------|
| 0 (baseline) | - | Random policy, ~0% success |
| 2,048 | 6 min | Baby AI, learning basics |
| 10,240 | 30 min | ~20% success rate |
| 20,480 | 1 hr | ~50% success rate |
| 51,200 | 2.5 hrs | ~70% success rate |
| 102,400 | 5 hrs | ~80%+ success rate |

### 5.2 Recommended Training Strategy

**Phase 1: Quick Test (2k steps)**
```bash
python scripts/train.py --timesteps 2048
python scripts/evaluate.py --model-path models/trained_agent.zip --n-episodes 5
python scripts/results.py
```
*Purpose: Verify setup and see initial learning*

**Phase 2: Standard Training (10k steps)**
```bash
python scripts/train.py --timesteps 10240
python scripts/evaluate.py --model-path models/trained_agent.zip --n-episodes 10
python scripts/results.py
```
*Purpose: Get decent performance, ~20% success*

**Phase 3: Production Training (50k+ steps)**
```bash
python scripts/train.py --timesteps 51200
python scripts/evaluate.py --model-path models/trained_agent.zip --n-episodes 20
python scripts/results.py
```
*Purpose: Achieve excellent performance, 70%+ success*

### 5.3 Monitor Training Progress

```bash
# Start TensorBoard
tensorboard --logdir tensorboard_logs

# Open in browser
# http://localhost:6006
```

**Key Metrics to Watch:**
- **ep_rew_mean**: Average reward (should increase)
- **ep_len_mean**: Episode length (should stabilize)
- **policy_loss**: Policy gradient loss
- **value_loss**: Value function loss

---

## 6. Evaluation

### 6.1 Standard Evaluation

```bash
python scripts/evaluate.py \
    --model-path models/trained_agent.zip \
    --n-episodes 10
```

Results saved to: `results/evaluation.json`

### 6.2 Multiple Runs Comparison

```bash
# Run 1: Baseline (2k steps)
python scripts/train.py --timesteps 2048
python scripts/evaluate.py --model-path models/trained_agent.zip --n-episodes 10
copy results\evaluation.json results\baseline_2k.json

# Run 2: Improved (10k steps)
python scripts/train.py --timesteps 10240
python scripts/evaluate.py --model-path models/trained_agent.zip --n-episodes 10
copy results\evaluation.json results\improved_10k.json

# Compare
python scripts/results.py --compare results/baseline_2k.json results/improved_10k.json
```

---

## 7. Results Analysis

### 7.1 Understanding Metrics

**Success Criteria:**
- Apogee within ±10% of target (3,000m)
- Landing distance < 2,500m
- Rocket stability maintained

**Reward Scale:**
- `+0.5 to +1.0`: Excellent
- `+0.0 to +0.5`: Good
- `-0.5 to +0.0`: Moderate
- `< -0.5`: Poor

### 7.2 Results Display

```bash
# Basic display
python scripts/results.py

# Show all episodes
python scripts/results.py --show-all

# Compare multiple runs
python scripts/results.py --compare results/run1.json results/run2.json

# Skip insights
python scripts/results.py --no-insights
```

### 7.3 Interpreting Results

**Example Output:**
```
🎯 SUCCESS METRICS
Total Episodes:        10
Successful Launches:    7
Success Rate:       70.0%

💰 REWARD METRICS
Average Reward:    0.2845 ± 0.0892

🚀 APOGEE METRICS
Average Apogee:    3050.2m ± 85.3m
Average Error:       78.4m

💡 PERFORMANCE INSIGHTS
✅ Excellent success rate! Model is performing well.
✅ Apogee accuracy excellent: 2.6% error
✅ Landing precision excellent!
```

---

## 8. Advanced Usage

### 8.1 Custom Reward Functions

Edit `windrider/environment.py`:

```python
reward_config = {
    'type': 'weighted',
    'target_apogee': 4500,  # Adjust target
    'max_landing_distance': 3000,  # More lenient
    'apogee_weight': 0.7,  # Prioritize apogee
    'landing_weight': 0.3,
}
```

### 8.2 Different Motors

Edit `windrider/environment.py`:

```python
thrust_source = 'data/motors/cesaroni/Cesaroni_M1101.eng'  # Smaller motor
# Or
thrust_source = 'data/motors/aerotech/AeroTech_L2200G.eng'  # Bigger motor
```

### 8.3 Weather Modes

```python
# Synthetic (random wind)
env = RocketEnv(weather_mode='synthetic')

# Real-time GFS data (requires internet)
env = RocketEnv(weather_mode='gfs')

# Mixed (50/50)
env = RocketEnv(weather_mode='mixed')
```

---

## 9. Troubleshooting

### Issue: Import Error - stable_baselines3

**Error:**
```
ImportError: No module named 'stable_baselines3'
```

**Solution:**
```bash
pip install stable-baselines3[extra]
```

### Issue: Import Error - tqdm, rich

**Error:**
```
ImportError: You must install tqdm and rich...
```

**Solution:**
```bash
pip install stable-baselines3[extra]
```

### Issue: Model Not Found

**Error:**
```
FileNotFoundError: models/trained_agent.zip
```

**Solution:**
```bash
# Check if model exists
ls models/

# Train model first
python scripts/train.py --timesteps 2048

# Use correct path
python scripts/evaluate.py --model-path models/trained_agent.zip
```

### Issue: Environment Not Found

**Error:**
```
ModuleNotFoundError: No module named 'windrider'
```

**Solution:**
```bash
# Activate virtual environment
.\venv\Scripts\activate

# Reinstall package
pip install -e .
```

### Issue: Training Too Slow

**Symptoms**: Very low FPS (< 2)

**Solutions:**
1. Use smaller rollout buffer
2. Reduce network size
3. Use simpler algorithm (A2C instead of PPO)
4. Train with fewer timesteps initially

---

## 📚 Additional Resources

- **Notebooks**: See `notebooks/` for interactive tutorials
- **API Reference**: See `docs/API_REFERENCE.md`
- **Quick Reference**: See `docs/QUICK_REFERENCE.md`
- **RocketPy Docs**: https://docs.rocketpy.org/
- **Stable-Baselines3**: https://stable-baselines3.readthedocs.io/

---

## 🤝 Getting Help

- **GitHub Issues**: Report bugs and request features
- **Discussions**: Ask questions and share results
- **Email**: contact@example.com

---

**Happy Training! 🚀**