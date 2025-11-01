import matplotlib.pyplot as plt
import os

def save_plot(fig: plt.Figure, filename: str, save_dir: str = "plots"):
    """
    Saves a Matplotlib figure to a file.

    Args:
        fig (plt.Figure): The figure to save.
        filename (str): The name of the file to save.
        save_dir (str, optional): The directory to save the file in. Defaults to "plots".
    """
    os.makedirs(save_dir, exist_ok=True)
    filepath = os.path.join(save_dir, filename)
    fig.savefig(filepath)
    plt.close(fig) # Close the figure to free up memory
    print(f"Plot saved to {filepath}")
