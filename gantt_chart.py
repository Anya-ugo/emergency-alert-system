import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

phases = ["Planning", "Requirement Analysis", "System Development", "Testing & Evaluation", "Analysis & Write-Up"]
start_weeks = [1, 3, 5, 9, 11]
durations = [2, 2, 4, 2, 2]
deliverables = ["Ethics forms", "User stories", "MVP v1.0", "Evaluation Report", "Dissertation Chapters 4–5"]
colors = ['#4B9CD3', '#5CB85C', '#F0AD4E', '#D9534F', '#9370DB']

fig, ax = plt.subplots(figsize=(10, 5))
for i, (phase, start, duration, color) in enumerate(zip(phases, start_weeks, durations, colors)):
    ax.barh(phase, duration, left=start, height=0.5, color=color, edgecolor='black')
    ax.text(start + duration/2, i, deliverables[i], ha='center', va='center', fontsize=9, weight='bold')

ax.set_xlabel("Project Weeks")
ax.set_ylabel("Project Phases")
ax.set_title("Figure 3.4: Project Workflow and Gantt Schedule Overview (Author, 2025)")
ax.set_xlim(0, 13)
ax.invert_yaxis()
ax.grid(True, axis='x', linestyle='--', alpha=0.6)

plt.tight_layout()
plt.savefig("Figure_3_4_Gantt_Schedule.png", dpi=300)
plt.show()
