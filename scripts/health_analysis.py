import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 1. THEME SETUP (The 'Scientific Professional' Look)
plt.rcParams['figure.facecolor'] = 'white'
MAIN_BLUE = '#2471A3'
LIGHT_GRAY = '#E5E8E8'

# Load/Prep
daily_df = pd.read_csv('daily_steps_clean.csv')
hourly_df = pd.read_csv('hourly_steps_clean.csv')
daily_df['Date'] = pd.to_datetime(daily_df['Date'])
daily_df['Day_of_Week'] = daily_df['Date'].dt.day_name()
day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

# ---------------------------------------------------------
# VIS 1: LONG-TERM BEHAVIOR (The 'Cloud' Scatter + Trend)
# ---------------------------------------------------------
plt.figure(figsize=(14, 6))
plt.scatter(daily_df['Date'], daily_df['steps'], color=MAIN_BLUE, alpha=0.1, s=15)
daily_df['Trend'] = daily_df['steps'].rolling(window=30, center=True).mean()
plt.plot(daily_df['Date'], daily_df['Trend'], color=MAIN_BLUE, linewidth=2.5, label='30-Day Trend')

# Annotation
max_steps = daily_df['steps'].max()
max_date = daily_df.loc[daily_df['steps'].idxmax(), 'Date']
plt.annotate(f'Personal Record: {max_steps:,} steps', xy=(max_date, max_steps), 
             xytext=(max_date, max_steps+3000), arrowprops=dict(arrowstyle='->', color=MAIN_BLUE),
             fontsize=10, fontweight='bold', color=MAIN_BLUE)

plt.title('Five-Year Step Evolution', fontsize=16, fontweight='bold', loc='left')
plt.ylabel('Daily Steps', color='gray')
sns.despine()
plt.show()

# ---------------------------------------------------------
# VIS 2: THE HOURLY RHYTHM (Sequential Gradient)
# ---------------------------------------------------------
avg_hourly = hourly_df.groupby('Hour')['steps'].mean().reset_index()

plt.figure(figsize=(12, 5))
# Bringing back the gradient palette (it's much more visually pleasing)
sns.barplot(data=avg_hourly, x='Hour', y='steps', palette='Blues_d')

plt.title('Daily Rhythm: Average Steps by Hour', fontsize=16, fontweight='bold', loc='left')
plt.ylabel('Avg Steps', color='gray')
plt.text(20, avg_hourly.iloc[20]['steps']+10, "Evening Peak", color=MAIN_BLUE, fontweight='bold', ha='center')
sns.despine()
plt.show()

# ---------------------------------------------------------
# VIS 3: WEEKDAY CONSISTENCY (Violin Plot - The "Pro" Choice)
# ---------------------------------------------------------
plt.figure(figsize=(12, 6))
# A Violin plot shows the "shape" of your days. Wide = many days at that step count.
sns.violinplot(data=daily_df, x='Day_of_Week', y='steps', order=day_order, 
               palette='Blues', inner="quartile", linewidth=1.5)

plt.title('Weekday Consistency: Step Distribution', fontsize=16, fontweight='bold', loc='left')
plt.ylabel('Total Steps', color='gray')
plt.xlabel('')
sns.despine()
plt.show()

# ---------------------------------------------------------
# VIS 4: THE ACTIVITY MATRIX (Back to the Best Palette)
# ---------------------------------------------------------
hourly_df['Day_of_Week'] = pd.to_datetime(hourly_df['timestamp']).dt.day_name()
heatmap_data = hourly_df.pivot_table(index='Day_of_Week', columns='Hour', values='steps', aggfunc='mean').reindex(day_order)

plt.figure(figsize=(15, 5))
# YlGnBu is the industry standard for a reason—it's perfect for this.
sns.heatmap(heatmap_data, cmap='YlGnBu', cbar_kws={'label': 'Avg Steps'}, linewidths=.5)

plt.title('Weekly Step Distribution Heatmap', fontsize=16, fontweight='bold', loc='left')
plt.xlabel('Hour of Day')
plt.ylabel('')
plt.show()