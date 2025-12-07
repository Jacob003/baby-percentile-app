import os

from flask import Flask, render_template, request, url_for
import numpy as np

# Use a non-GUI backend for matplotlib (avoids GUI warning in Flask)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

app = Flask(__name__)

# Ensure static folder exists (for plot saving)
os.makedirs("static", exist_ok=True)


# ---- Simple WHO-like model (placeholder) ----
def generate_population(age_months):
    """
    Very simple model for demonstration:
    mean weight increases with age.
    """
    mean = 3.3 + (age_months * 0.8)
    std = 0.7
    np.random.seed(42)
    population = np.random.normal(mean, std, 500)
    return population


def calculate_percentile(weight, population):
    percentile = (np.sum(population < weight) / len(population)) * 100
    return percentile


def plot_box(population, baby_weight):
    """
    Create a boxplot, mark baby's weight, save it into static/plot.png
    and RETURN the file path (this is important!).
    """
    plt.figure(figsize=(6, 5))
    plt.boxplot(population, vert=True)
    plt.scatter(1, baby_weight, s=80)  # mark baby weight
    plt.text(1.05, baby_weight, f"{baby_weight} kg", va="center")
    plt.title("Weight Distribution")
    plt.ylabel("Weight (kg)")
    plt.xticks([1], ["Population"])
    plt.grid(True, axis="y", linestyle="--", alpha=0.4)

    plot_path = os.path.join("static", "plot.png")
    plt.savefig(plot_path, bbox_inches="tight")
    plt.close()

    return plot_path  # <<-- THIS is what was missing if you got None


def interpret_percentile(p):
    """
    Rough interpretation bands.
    You can tweak the ranges and wording as you like.
    """
    if p < 3:
        category = "significantly below average"
        message = (
            "Your baby's weight is much lower than most babies of the same age in "
            "this simulated population. This could be fine in some cases, but it's "
            "worth discussing with a healthcare professional, especially if you have concerns."
        )
    elif p < 15:
        category = "below average"
        message = (
            "Your baby's weight is lower than many babies of the same age in this model. "
            "On its own, this may still be normal, but growth trends over time are more important "
            "than a single point."
        )
    elif p <= 85:
        category = "around average"
        message = (
            "Your baby's weight is within a broad 'typical' range in this simulated population. "
            "Many healthy babies fall in this area."
        )
    elif p <= 97:
        category = "above average"
        message = (
            "Your baby's weight is higher than many babies of the same age in this model. "
            "This isn’t necessarily a problem, but it’s good to keep an eye on overall growth and nutrition."
        )
    else:
        category = "significantly above average"
        message = (
            "Your baby's weight is much higher than most babies of the same age in this simulated population. "
            "If you are unsure whether this is expected, consider talking with a healthcare professional."
        )

    return category, message


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        age = float(request.form["age"])
        weight = float(request.form["weight"])

        population = generate_population(age)
        percentile = calculate_percentile(weight, population)
        image_file = plot_box(population, weight)  # returns "static/plot.png"

        category, interpretation = interpret_percentile(percentile)

        return render_template(
            "result.html",
            age=age,
            weight=weight,
            percentile=round(percentile, 1),
            category=category,
            interpretation=interpretation,
            image_path=url_for("static", filename=os.path.basename(image_file)),
        )

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
