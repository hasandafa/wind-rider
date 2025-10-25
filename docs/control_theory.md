# Control Theory in WindRider

## Introduction

This document explains the simple control concepts used in WindRider. We deliberately avoid advanced control theory and complex mathematics, focusing instead on practical, understandable approaches.

## Why Simple Control?

**Philosophy**: Keep it simple, practical, and educational
- No advanced control libraries (no `python-control`, no `slycot`)
- Manual implementation with NumPy for transparency
- Focus on concepts anyone can understand
- Empirical validation over theoretical proofs

## Wind Drift Physics

### Basic Ballistics

When a rocket travels through air, wind pushes it sideways:

```
Drift Distance ≈ Wind Speed × Flight Time
```

For a rocket ascending to 3000m in ~60 seconds with 10 m/s crosswind:
```
Drift ≈ 10 m/s × 60 s = 600 meters
```

### Compensation Strategy

To compensate, we aim slightly upwind:

```python
compensation_angle = arctan(drift_distance / target_altitude)
corrected_azimuth = desired_azimuth - compensation_angle
```

## Simple Wind Compensation

### Algorithm

```python
def compensate_wind(azimuth, wind_speed, wind_direction):
    # Estimate drift
    flight_time = 60  # seconds (rough estimate)
    drift = wind_speed * flight_time * 0.7  # 70% compensation factor
    
    # Calculate compensation angle
    compensation = arctan(drift / 3000)  # target altitude
    
    # Adjust azimuth opposite to wind
    corrected = azimuth - compensation * sign(wind_direction - azimuth)
    
    return corrected
```

### When It Works Well
- Steady, predictable winds
- Simple wind profiles
- Known flight characteristics

### Limitations
- Doesn't handle wind shear well
- Assumes constant wind
- No adaptation during flight

## PID Control Basics

### What is PID?

PID (Proportional-Integral-Derivative) is a simple feedback controller:

- **P (Proportional)**: React to current error
  - `P_term = Kp × error`
  - Larger error → stronger correction

- **I (Integral)**: Correct accumulated error
  - `I_term = Ki × ∫error dt`
  - Eliminates steady-state offset

- **D (Derivative)**: Predict future error
  - `D_term = Kd × d(error)/dt`
  - Dampens oscillations

### Total Output
```
output = Kp×error + Ki×∫error + Kd×(d(error)/dt)
```

### Example Implementation

```python
class SimplePID:
    def __init__(self, kp=1.0, ki=0.0, kd=0.0):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.integral = 0
        self.last_error = 0
    
    def update(self, error, dt):
        # P term
        p = self.kp * error
        
        # I term
        self.integral += error * dt
        i = self.ki * self.integral
        
        # D term
        d = self.kd * (error - self.last_error) / dt
        self.last_error = error
        
        return p + i + d
```

## Hybrid RL + Control

### Design Rationale

Combine strengths of both approaches:
- **RL**: Strategic planning (which direction to launch?)
- **Control**: Tactical corrections (compensate for immediate wind)

### Implementation Concept

```python
# RL decides base strategy
base_inclination, base_azimuth = rl_agent.predict(weather_state)

# Control system makes minor adjustments
if use_control_corrections:
    corrected_azimuth = controller.compensate_wind(
        base_azimuth, current_wind_speed, current_wind_direction
    )
else:
    corrected_azimuth = base_azimuth

# Execute
launch(inclination, corrected_azimuth)
```

## Stability Considerations

### Aerodynamic Stability

A rocket is stable when the Center of Pressure (CP) is behind the Center of Gravity (CG):

```
Static Margin = (CP - CG) / diameter
```

**Rule of Thumb**: Static margin > 1.5 calibers for stable flight

### Practical Checks

1. **Static Margin Check**
   ```python
   if (cp - cg) / diameter < 1.5:
       warning("Rocket may be unstable!")
   ```

2. **Launch Angle Safety**
   ```python
   if abs(90 - inclination) > 15:
       warning("Large tilt angles may cause instability!")
   ```

3. **Flight Validation**
   - Monitor attitude angles during flight
   - Check for excessive oscillations
   - Verify no divergence/tumbling

## References

### Educational Resources
- **RocketPy Documentation**: https://docs.rocketpy.org/
- **Basic Control Theory**: "Feedback Control of Dynamic Systems" by Franklin et al.
- **Rocket Stability**: OpenRocket handbook

### Why No Advanced Theory?

We intentionally avoid:
- State-space representations
- Laplace transforms
- Root locus analysis
- Bode plots
- Nyquist stability criterion

**Reason**: These are powerful tools but add complexity beyond what's needed for our specific problem. Our empirical approach with RL achieves good results without them.

## Summary

WindRider uses:
- ✅ Simple physics-based wind compensation
- ✅ Empirical stability checks
- ✅ RL for strategy learning
- ✅ Minimal math, maximum clarity

We avoid:
- ❌ Complex control theory
- ❌ Advanced math libraries
- ❌ Over-engineering

**Result**: Practical, understandable, effective rocket launch optimization!