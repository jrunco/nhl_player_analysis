import numpy as np
import pandas as pd

import seaborn as sns
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
import matplotlib.colors as mcolors
from matplotlib import rc
plt.rcParams.update({'font.size':22})

from IPython.display import display, HTML
from datetime import date, datetime, timedelta

from pathlib import Path
import sys


def toi_string_to_float(df, str_param_name, float_param_name):

    # convert avgToi from a string to a float
    minutes = np.zeros(len(df))
    seconds = np.zeros(len(df))
    for i in range(len(df)):
        minutes[i], seconds[i] = map(int, df[str_param_name].values[i].split(":"))
    df[float_param_name] = minutes + (seconds / 60.)

    return df


def get_dates_and_weekdays(start_str, end_str, date_format="%Y-%m-%d"):
    # Convert string inputs to datetime objects
    start_date = datetime.strptime(start_str, date_format)
    end_date = datetime.strptime(end_str, date_format)

    date_strings = []
    days_of_week = []

    current_date = start_date
    # Loop inclusively from start_date to end_date
    while current_date <= end_date:
        # Append date formatted as a string
        date_strings.append(current_date.strftime(date_format))

        # Append the full name of the day of the week (e.g., 'Monday')
        # Use "%a" if you want short names instead (e.g., 'Mon')
        days_of_week.append(current_date.strftime("%A"))

        # Move to the next day
        current_date += timedelta(days=1)

    return date_strings, days_of_week


def format_table_stats(stat_arr, stat_name):

    idx_max = np.argmax(stat_arr)+1
    idx_min = np.argmin(stat_arr)+1

    stat_arr_obj = stat_arr.astype(object)
    #stat_arr_obj = np.array([f"{x:.2f}" for x in stat_arr_obj], dtype=object)
    stat_arr_obj = np.array([f"{x:g}" for x in stat_arr_obj], dtype=object)
    stat_arr_obj = np.insert(stat_arr_obj, 0, stat_name)
    '''
    # Find index of the largest value
    stat_arr = np.insert(stat_arr, 0, -9999.)
    idx_max = np.argmax(stat_arr)
    # Find index of the smallest value
    stat_arr[0] = np.inf
    idx_min = np.argmin(stat_arr)
    '''
    # Create row data, bolding the largest value
    '''
    row_data = [
        str(val) if i != idx_max else f"\033[1;92m{val}\033[0m"
        #str(val) if i != idx_max f"\033[1;31m{val}\033[0m" elif i != idx_min else f"\033[1;92m{val}\033[0m"
        for i, val in enumerate(stat_arr_obj)
    ]
    '''
    row_data = [""] * len(stat_arr_obj)
    for i, val in enumerate(stat_arr_obj):
        if i == idx_max:
            row_data[i] = f"\033[1;92m{val}\033[0m"
        elif i == idx_min:
            row_data[i] = f"\033[1;31m{val}\033[0m"
        else:
            row_data[i] = str(val)

    return row_data


def format_schedule_stats(stat_arr, stat_name):

    stat_arr_obj = stat_arr.astype(object)
    stat_arr_obj = np.array([f"{x:g}" for x in stat_arr_obj], dtype=object)
    stat_arr_obj = np.insert(stat_arr_obj, 0, stat_name)

    row_data = [""] * len(stat_arr_obj)
    for i, val in enumerate(stat_arr_obj):
        row_data[i] = str(val)

        '''
        # consider something like this if I want to bold rows
        if i == 0:
            continue
        elif i == 1:
            if val > 3:
                row_data[i] = f"\033[1;92m{val}\033[0m"
            elif val < 3:
                row_data[i] = f"\033[1;31m{val}\033[0m"
            else:
                row_data[i] = str(val)
        '''
    return row_data


def plot_stat_per_game(ax, ax_str, df, include_avg, stat, title, ylabel):

    for x, y, path in zip(df["season_plot"], df[stat], df["team_img"]):
        try:
            # Load image array
            img_array = plt.imread(path)

            # Wrap image in OffsetImage. Use 'zoom' to scale its visual size.
            img_box = OffsetImage(img_array, zoom=0.05)

            # Position the box at the specific (x, y) data point
            ab = AnnotationBbox(img_box, (x, y), frameon=False, zorder=100)

            # Add the custom marker to your plot
            ax.add_artist(ab)
        except FileNotFoundError:
            print(f"Warning: {path} not found. Skipping point ({x}, {y}).")

    if include_avg:
        ax.axhline(y=np.mean(df[stat]), color='tab:green', linewidth=8, zorder=10)
        #plt.axhline(y=np.mean(df["goals"][1:]), color='tab:green', linewidth=2) # this would exclude their rookie season from the average

        ax.axhline(y=np.mean(df[stat])+np.std(df[stat]), color='tab:green', linestyle='--', linewidth=4, zorder=10)
        ax.axhline(y=np.mean(df[stat])-np.std(df[stat]), color='tab:green', linestyle='--', linewidth=4, zorder=10)
        ax.fill_between(df["season_plot"], np.mean(df[stat])+np.std(df[stat]),
            np.mean(df[stat])-np.std(df[stat]), color="gray", alpha=0.3, zorder=1)

    # set xlim and ylim
    xmin, xmax = min(df["season_plot"]), max(df["season_plot"])
    ymin, ymax = min(df[stat]), max(df[stat])
    x_pad = (xmax - xmin) * 0.1
    y_pad = (ymax - ymin) * 0.1
    ax.set_xlim(xmin - x_pad, xmax + x_pad)
    ax.set_ylim(ymin - y_pad, ymax + y_pad)

    ax.set_title(title)
    ax.set_xlabel("Season")
    ax.set_ylabel(ylabel)
    #ax.set_xticks(df["season"], df["season_label"])
    ax.tick_params(axis='x', labelrotation=45)
    ax.grid(True, alpha=0.3)
