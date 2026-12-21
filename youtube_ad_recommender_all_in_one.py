"""
youtube_ad_recommender_all_in_one.py
--------------------------------------
Everything in ONE file: model training + product-to-YouTuber recommender + Tkinter GUI.

Needs in the same folder: youtubers_data.csv

Run:
    python youtube_ad_recommender_all_in_one.py
Or in Jupyter (local Jupyter only, not Colab):
    %run youtube_ad_recommender_all_in_one.py
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox

import pandas as pd
import joblib
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import LabelEncoder
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

DATA_FILE = "youtubers_data.csv"
MODEL_FILE = "model.joblib"
ENCODER_FILE = "country_encoder.joblib"

BROAD_CATEGORY_MAP = {
    "fashion": "Lifestyle", "beauty": "Lifestyle", "travel": "Lifestyle", "food": "Lifestyle",
    "music": "Entertainment", "gaming": "Entertainment", "sports": "Entertainment", "comedy": "Entertainment",
    "technology": "Education", "education": "Education",
}
BROAD_LABELS = {0: "Lifestyle", 1: "Entertainment", 2: "Education"}

PRODUCT_KEYWORDS = {
    "beauty": ["perfume", "fragrance", "cologne", "makeup", "cosmetic", "cosmetics",
               "lipstick", "skincare", "skin care", "cream", "shampoo", "conditioner",
               "foundation", "mascara", "nail polish", "beauty"],
    "fashion": ["clothes", "clothing", "dress", "shoes", "sneakers", "jewelry",
                "watch", "bag", "handbag", "fashion", "jacket", "accessories"],
    "technology": ["phone", "smartphone", "laptop", "gadget", "software", "app",
                   "camera", "headphones", "earbuds", "tech", "computer", "tablet", "smartwatch"],
    "food": ["restaurant", "recipe", "snack", "beverage", "coffee", "tea",
             "drink", "food", "meal kit", "cooking", "kitchen"],
    "travel": ["hotel", "travel", "tourism", "luggage", "airline", "resort",
               "vacation", "flight", "backpack"],
    "sports": ["sportswear", "gym", "fitness", "protein", "supplement", "sports",
               "workout", "training gear", "athletic"],
    "gaming": ["video game", "console", "controller", "gaming chair", "gaming pc", "game", "gaming"],
    "music": ["headphone", "instrument", "guitar", "piano", "concert", "music", "speaker", "microphone"],
    "education": ["book", "course", "stationery", "e-learning", "tutoring", "school supplies", "education"],
    "comedy": ["comedy", "entertainment show", "sketch"],
}

FONT_TITLE = ("Georgia", 16, "bold")
FONT_LABEL = ("Georgia", 10)
FONT_BOLD = ("Georgia", 10, "bold")
BG = "#f4f1ea"
ACCENT = "#7a1f1f"


# ---------------------------------------------------------------------------
# Part 1: Model training (predicts broad Category from Views/Subscribers/Country)
# ---------------------------------------------------------------------------
def train_and_save_model():
    df = pd.read_csv(DATA_FILE)
    df["Category_raw"] = df["Category"].str.strip().str.lower()
    df["Category_broad"] = df["Category_raw"].map(BROAD_CATEGORY_MAP)
    df = df.dropna(subset=["Category_broad"])

    country_encoder = LabelEncoder()
    df["Country_enc"] = country_encoder.fit_transform(df["Country"])
    df["Category_enc"] = df["Category_broad"].map({v: k for k, v in BROAD_LABELS.items()})

    X = df[["Views", "Subscribers", "Country_enc"]]
    y = df["Category_enc"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    candidates = {
        "KNN": GridSearchCV(KNeighborsClassifier(), {"n_neighbors": [3, 5, 7]}, cv=3),
        "Decision Tree": GridSearchCV(DecisionTreeClassifier(class_weight="balanced", random_state=42),
                                       {"max_depth": [3, 5, 10]}, cv=3),
        "Naive Bayes": GaussianNB(),
        "Random Forest": GridSearchCV(RandomForestClassifier(class_weight="balanced", random_state=42),
                                       {"n_estimators": [50, 100]}, cv=3),
    }

    best_name, best_model, best_acc = None, None, -1
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        acc = accuracy_score(y_test, model.predict(X_test))
        print(f"{name}: accuracy = {acc:.3f}")
        if acc > best_acc:
            best_name, best_model, best_acc = name, model, acc

    print(f"\nBest model: {best_name} ({best_acc:.3f} accuracy)")
    joblib.dump(best_model, MODEL_FILE)
    joblib.dump(country_encoder, ENCODER_FILE)
    return best_model, country_encoder


def load_or_train_model():
    if os.path.exists(MODEL_FILE) and os.path.exists(ENCODER_FILE):
        return joblib.load(MODEL_FILE), joblib.load(ENCODER_FILE)
    print("No saved model found — training now...")
    return train_and_save_model()


# ---------------------------------------------------------------------------
# Part 2: Product -> Category recommender
# ---------------------------------------------------------------------------
def match_category(product: str):
    product = product.strip().lower()
    if not product:
        return None
    for category, keywords in PRODUCT_KEYWORDS.items():
        for kw in keywords:
            if kw in product or product in kw:
                return category
    return None


def recommend_youtubers(product: str, top_n: int = 5):
    category = match_category(product)
    if category is None:
        return None, None

    df = pd.read_csv(DATA_FILE)
    df["Category_raw"] = df["Category"].str.strip().str.lower()
    df = df.drop_duplicates(subset=["Channel Name", "Channel URL"])
    subset = df[df["Category_raw"] == category].copy()

    subset["Reach_Score"] = subset["Subscribers"] * 0.4 + subset["Views"] * 0.6
    subset = subset.sort_values("Reach_Score", ascending=False).head(top_n)
    return category, subset[["Channel Name", "Subscribers", "Views", "Country", "Channel URL"]]


# ---------------------------------------------------------------------------
# Part 3: Tkinter GUI
# ---------------------------------------------------------------------------
class App(tk.Tk):
    def __init__(self, model, country_encoder):
        super().__init__()
        self.model = model
        self.country_encoder = country_encoder

        self.title("YouTuber Insights & Ad Recommender")
        self.geometry("720x560")
        self.configure(bg=BG)
        self.resizable(False, False)

        self._build_header()

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook.Tab", font=FONT_BOLD, padding=[16, 8])
        style.configure("TFrame", background=BG)
        style.configure("TButton", font=FONT_BOLD, padding=6)

        notebook = ttk.Notebook(self)
        notebook.pack(expand=True, fill="both", padx=16, pady=(0, 16))

        predictor_tab = ttk.Frame(notebook)
        recommender_tab = ttk.Frame(notebook)
        notebook.add(predictor_tab, text="  Category Predictor  ")
        notebook.add(recommender_tab, text="  Ad Recommender  ")

        self._build_predictor_tab(predictor_tab)
        self._build_recommender_tab(recommender_tab)

    def _build_header(self):
        header = tk.Frame(self, bg=ACCENT, height=64)
        header.pack(fill="x")
        tk.Label(header, text="YouTuber Insights & Ad Recommender",
                 font=FONT_TITLE, bg=ACCENT, fg="white", pady=14).pack()

    def _build_predictor_tab(self, parent):
        frame = ttk.Frame(parent, padding=24)
        frame.pack(expand=True, fill="both")

        tk.Label(frame, text="Predict a channel's category from its stats",
                 font=FONT_BOLD, bg=BG).grid(row=0, column=0, columnspan=2, pady=(0, 16), sticky="w")

        tk.Label(frame, text="Views:", font=FONT_LABEL, bg=BG).grid(row=1, column=0, sticky="e", pady=6)
        self.views_entry = ttk.Entry(frame, width=28)
        self.views_entry.grid(row=1, column=1, pady=6, padx=8)

        tk.Label(frame, text="Subscribers:", font=FONT_LABEL, bg=BG).grid(row=2, column=0, sticky="e", pady=6)
        self.subs_entry = ttk.Entry(frame, width=28)
        self.subs_entry.grid(row=2, column=1, pady=6, padx=8)

        tk.Label(frame, text="Country:", font=FONT_LABEL, bg=BG).grid(row=3, column=0, sticky="e", pady=6)
        countries = list(self.country_encoder.classes_)
        self.country_var = tk.StringVar(value=countries[0])
        ttk.Combobox(frame, textvariable=self.country_var, values=countries,
                     state="readonly", width=25).grid(row=3, column=1, pady=6, padx=8)

        ttk.Button(frame, text="Predict Category", command=self._predict_category).grid(
            row=4, column=0, columnspan=2, pady=18)

        self.predict_result = tk.Label(frame, text="", font=("Georgia", 13, "bold"), bg=BG, fg=ACCENT)
        self.predict_result.grid(row=5, column=0, columnspan=2, pady=8)

    def _predict_category(self):
        try:
            views = float(self.views_entry.get())
            subs = float(self.subs_entry.get())
        except ValueError:
            messagebox.showwarning("Invalid input", "Views aur Subscribers numbers mein likhein.")
            return

        country_enc = self.country_encoder.transform([self.country_var.get()])[0]
        input_df = pd.DataFrame([{"Views": views, "Subscribers": subs, "Country_enc": country_enc}])
        pred = self.model.predict(input_df)[0]
        self.predict_result.config(text=f"Predicted Category: {BROAD_LABELS.get(pred, 'Unknown')}")

    def _build_recommender_tab(self, parent):
        frame = ttk.Frame(parent, padding=24)
        frame.pack(expand=True, fill="both")

        tk.Label(frame, text="Which YouTuber should you approach for your ad?",
                 font=FONT_BOLD, bg=BG).pack(anchor="w", pady=(0, 12))

        input_row = ttk.Frame(frame)
        input_row.pack(fill="x", pady=(0, 12))
        tk.Label(input_row, text="Product:", font=FONT_LABEL, bg=BG).pack(side="left")
        self.product_entry = ttk.Entry(input_row, width=30)
        self.product_entry.pack(side="left", padx=8)
        ttk.Button(input_row, text="Find Best YouTuber", command=self._find_youtuber).pack(side="left")

        self.category_label = tk.Label(frame, text="", font=FONT_BOLD, bg=BG, fg=ACCENT)
        self.category_label.pack(anchor="w", pady=(4, 8))

        columns = ("channel", "subs", "views", "country")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=8)
        for col, label, width in [
            ("channel", "Channel Name", 220), ("subs", "Subscribers", 120),
            ("views", "Views", 130), ("country", "Country", 90),
        ]:
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, anchor="center")
        self.tree.pack(fill="both", expand=True)

    def _find_youtuber(self):
        product = self.product_entry.get().strip()
        if not product:
            messagebox.showwarning("Empty input", "Pehle koi product name likhein (e.g. perfume).")
            return

        category, results = recommend_youtubers(product)
        for row in self.tree.get_children():
            self.tree.delete(row)

        if category is None:
            self.category_label.config(text="Could not match this product to a category. Try another word.")
            return

        self.category_label.config(text=f'"{product}" -> matched to category: {category.title()}')
        for _, row in results.iterrows():
            self.tree.insert("", "end", values=(
                row["Channel Name"], f'{int(row["Subscribers"]):,}',
                f'{int(row["Views"]):,}', row["Country"]))


# ---------------------------------------------------------------------------
# Run everything
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    trained_model, encoder = load_or_train_model()
    App(trained_model, encoder).mainloop()
