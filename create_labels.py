import argparse
import talib

import numpy as np
import pandas as pd

from tqdm import tqdm

from extern.feature_labels import FeatureLabelEx003
from extern.utils import DataToDisk


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        prog="Experiment 003 Label Creator",
        description = "Creates features and labels for AI models to train on")
    parser.add_argument('filename')
