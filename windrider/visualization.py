"""
Visualization Module
===================

Provides comprehensive visualization tools for rocket trajectories including:
- 2D/3D trajectory plots
- Landing pattern visualization
- Performance comparison charts
- Google Earth KML export

Example:
    >>> from windrider.visualization import Visualizer
    >>> viz = Visualizer()
    >>> viz.plot_trajectory_3d(trajectory_data)
    >>> viz.export_to_kml('flight.kml', trajectory_data)
"""

import logging
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from mpl_toolkits.mplot3d import Axes3D
import plotly.graph_objects as go
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path

try:
    import simplekml # type: ignore
    KML_AVAILABLE = True
except ImportError:
    KML_AVAILABLE = False
    logging.warning("simplekml not available, KML export disabled")


logger = logging.getLogger(__name__)


class Visualizer:
    """
    Comprehensive visualization toolkit for WindRider.
    
    Provides methods for plotting trajectories, performance metrics,
    and exporting to Google Earth format.
    """
    
    def __init__(self, style: str = 'seaborn-v0_8-darkgrid'):
        """
        Initialize visualizer.
        
        Args:
            style: Matplotlib style to use
        """
        try:
            plt.style.use(style)
        except:
            plt.style.use('default')
        self.figure_counter = 0
    
    def plot_trajectory_2d(
        self,
        x: np.ndarray,
        y: np.ndarray,
        title: str = "Rocket Trajectory",
        save_path: Optional[Path] = None
    ) -> Figure:
        """
        Plot 2D trajectory (downrange vs altitude).
        
        Args:
            x: Downrange distances (meters)
            y: Altitudes (meters)
            title: Plot title
            save_path: Path to save figure (optional)
            
        Returns:
            Matplotlib figure
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.plot(x, y, 'b-', linewidth=2)
        ax.scatter(x[0], y[0], c='green', s=100, marker='o', label='Launch', zorder=5)
        ax.scatter(x[-1], y[-1], c='red', s=100, marker='x', label='Landing', zorder=5)
        
        ax.set_xlabel('Downrange Distance (m)', fontsize=12)
        ax.set_ylabel('Altitude (m)', fontsize=12)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        plt.tight_layout()
        
        if save_path:
            fig.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Saved 2D trajectory to {save_path}")
        
        return fig
    
    def plot_trajectory_3d(
        self,
        x: np.ndarray,
        y: np.ndarray,
        z: np.ndarray,
        title: str = "Rocket Trajectory 3D",
        save_path: Optional[Path] = None
    ) -> Figure:
        """
        Plot 3D trajectory.
        
        Args:
            x: East coordinates (meters)
            y: North coordinates (meters)
            z: Altitude (meters)
            title: Plot title
            save_path: Path to save figure
            
        Returns:
            Matplotlib figure
        """
        fig = plt.figure(figsize=(12, 9))
        ax = fig.add_subplot(111, projection='3d')
        
        ax.plot(x, y, z, 'b-', linewidth=2, alpha=0.7)
        ax.scatter(x[0], y[0], z[0], c='green', s=200, marker='o', label='Launch')
        ax.scatter(x[-1], y[-1], z[-1], c='red', s=200, marker='x', label='Landing')
        
        ax.set_xlabel('East (m)', fontsize=11)
        ax.set_ylabel('North (m)', fontsize=11)
        ax.set_zlabel('Altitude (m)', fontsize=11)
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.legend()
        
        if save_path:
            fig.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Saved 3D trajectory to {save_path}")
        
        return fig
    
    def plot_trajectory_plotly(
        self,
        x: np.ndarray,
        y: np.ndarray,
        z: np.ndarray,
        title: str = "Interactive 3D Trajectory"
    ) -> go.Figure:
        """
        Create interactive 3D trajectory with Plotly.
        
        Args:
            x: East coordinates
            y: North coordinates  
            z: Altitude
            title: Plot title
            
        Returns:
            Plotly figure
        """
        fig = go.Figure()
        
        # Trajectory line
        fig.add_trace(go.Scatter3d(
            x=x, y=y, z=z,
            mode='lines',
            name='Trajectory',
            line=dict(color='blue', width=4)
        ))
        
        # Launch point
        fig.add_trace(go.Scatter3d(
            x=[x[0]], y=[y[0]], z=[z[0]],
            mode='markers',
            name='Launch',
            marker=dict(size=10, color='green', symbol='circle')
        ))
        
        # Landing point
        fig.add_trace(go.Scatter3d(
            x=[x[-1]], y=[y[-1]], z=[z[-1]],
            mode='markers',
            name='Landing',
            marker=dict(size=10, color='red', symbol='x')
        ))
        
        fig.update_layout(
            title=title,
            scene=dict(
                xaxis_title='East (m)',
                yaxis_title='North (m)',
                zaxis_title='Altitude (m)',
                aspectmode='manual',
                aspectratio=dict(x=1, y=1, z=0.5)
            ),
            height=700
        )
        
        return fig
    
    def export_to_kml(
        self,
        filename: str,
        trajectories: List[Dict[str, Any]],
        launch_site: Tuple[float, float, float] = (32.990254, -106.974998, 1400.0)
    ) -> Optional[Path]:
        """
        Export trajectories to Google Earth KML format.
        
        Args:
            filename: Output KML filename
            trajectories: List of trajectory dictionaries with 'lat', 'lon', 'alt', 'name'
            launch_site: (latitude, longitude, elevation) of launch site
            
        Returns:
            Path to KML file or None if export failed
        """
        if not KML_AVAILABLE:
            logger.error("simplekml not installed, cannot export KML")
            return None
        
        kml = simplekml.Kml()
        
        # Add launch site marker
        launch_point = kml.newpoint(name="Launch Site")
        launch_point.coords = [(launch_site[1], launch_site[0], launch_site[2])]
        launch_point.style.iconstyle.icon.href = 'http://maps.google.com/mapfiles/kml/shapes/flag.png'
        launch_point.style.iconstyle.scale = 1.5
        
        # Add each trajectory
        colors = ['ff0000ff', 'ff00ff00', 'ffff0000']  # KML color format: aabbggrr
        for i, traj in enumerate(trajectories):
            name = traj.get('name', f'Trajectory {i+1}')
            color = colors[i % len(colors)]
            
            # Create line
            line = kml.newlinestring(name=name)
            coords = [(lon, lat, alt) for lat, lon, alt in zip(
                traj['lat'], traj['lon'], traj['alt']
            )]
            line.coords = coords
            line.style.linestyle.color = color
            line.style.linestyle.width = 3
            line.altitudemode = simplekml.AltitudeMode.absolute
            line.extrude = 1
            
            # Add landing marker
            landing = kml.newpoint(name=f"{name} Landing")
            landing.coords = [(traj['lon'][-1], traj['lat'][-1], traj['alt'][-1])]
            landing.style.iconstyle.icon.href = 'http://maps.google.com/mapfiles/kml/shapes/target.png'
        
        # Save KML
        output_path = Path(filename)
        kml.save(str(output_path))
        logger.info(f"Exported trajectories to {output_path}")
        
        return output_path
    
    def plot_performance_comparison(
        self,
        methods: List[str],
        apogee_errors: List[List[float]],
        landing_distances: List[List[float]],
        save_path: Optional[Path] = None
    ) -> Figure:
        """
        Create comparison plot of different methods.
        
        Args:
            methods: List of method names
            apogee_errors: List of apogee error lists for each method
            landing_distances: List of landing distance lists for each method
            save_path: Path to save figure
            
        Returns:
            Matplotlib figure
        """
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # Apogee errors
        ax1.boxplot(apogee_errors, labels=methods)
        ax1.set_ylabel('Apogee Error (m)', fontsize=12)
        ax1.set_title('Apogee Accuracy Comparison', fontsize=13, fontweight='bold')
        ax1.grid(True, alpha=0.3, axis='y')
        
        # Landing distances
        ax2.boxplot(landing_distances, labels=methods)
        ax2.set_ylabel('Landing Distance (m)', fontsize=12)
        ax2.set_title('Landing Precision Comparison', fontsize=13, fontweight='bold')
        ax2.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        
        if save_path:
            fig.savefig(save_path, dpi=300, bbox_inches='tight')
            logger.info(f"Saved comparison plot to {save_path}")
        
        return fig