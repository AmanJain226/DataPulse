import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

def auto_graph(df, x_col, y_col, graph_type):
    try:
        fig, ax = plt.subplots(figsize=(10, 6))

        # Force numerical conversion
        x = pd.to_numeric(df[x_col], errors='coerce')
        y = pd.to_numeric(df[y_col], errors='coerce')

        # Drop NaN values
        clean = pd.DataFrame({'x': x, 'y': y}).dropna()
        x = clean['x']
        y = clean['y']

        # Check if enough data points exist
        if len(clean) < 2:
            ax.text(0.5, 0.5, 
                   "Not enough data to generate a graph.\nTry selecting different columns.",
                   ha='center', va='center', fontsize=14, color='red',
                   transform=ax.transAxes)
            return fig

        # Check if columns have any variation
        if x.std() == 0 or y.std() == 0:
            ax.text(0.5, 0.5,
                   "One of the selected columns has no variation.\nTry selecting different columns.",
                   ha='center', va='center', fontsize=14, color='red',
                   transform=ax.transAxes)
            return fig

        if graph_type == "Scatter Plot":
            ax.scatter(x, y, color='#2E75B6', alpha=0.6, s=40, edgecolors='none')
            z = np.polyfit(x, y, 1)
            x_line = np.linspace(x.min(), x.max(), 100)
            ax.plot(x_line, np.poly1d(z)(x_line), color='red',
                   linewidth=2, linestyle='--', label='Trend Line')

        elif graph_type == "Bar Chart":
            top = clean.nlargest(15, 'y')
            ax.bar(range(len(top)), top['y'], color='#2E75B6', alpha=0.8)
            ax.set_xticks(range(len(top)))
            ax.set_xticklabels(top['x'].astype(str), rotation=45,
                              ha='right', fontsize=9)

        elif graph_type == "Line Graph":
            sorted_clean = clean.sort_values('x')
            ax.plot(sorted_clean['x'], sorted_clean['y'], color='#2E75B6',
                   linewidth=2, marker='o', markersize=4)

        elif graph_type == "Histogram":
            ax.hist(x, bins=20, color='#2E75B6', alpha=0.8, edgecolor='white')
            ax.set_xlabel(x_col, fontsize=12)
            ax.set_ylabel("Frequency", fontsize=12)

        ax.set_xlabel(x_col, fontsize=12)
        ax.set_ylabel(y_col, fontsize=12)
        ax.set_title(f"{x_col} vs {y_col} — DataPulse", fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.2)
        ax.legend()
        plt.tight_layout()
        return fig

    except Exception as e:
        # If anything fails show a clean error graph instead of crashing
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.text(0.5, 0.5,
               f"Could not generate graph.\nTry selecting different columns.\n\nError: {str(e)}",
               ha='center', va='center', fontsize=12, color='red',
               transform=ax.transAxes)
        ax.axis('off')
        return fig