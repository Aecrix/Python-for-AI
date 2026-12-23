from __future__ import annotations

import streamlit as st

from recipe_llm import generate_recipe


st.set_page_config(
    page_title="Pantry Pilot",
    page_icon="🍳",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .stApp { background: #fffaf4; }
    [data-testid="stHeader"] { background: rgba(0,0,0,0); }
    .hero { padding: 2.4rem 0 1.2rem; }
    .eyebrow { color: #e05a33; font-weight: 700; letter-spacing: .12em; font-size: .78rem; }
    .hero h1 { color: #2c211d; font-size: 3rem; margin: .25rem 0 .5rem; }
    .hero p { color: #735f55; font-size: 1.08rem; max-width: 38rem; }
    [data-testid="stForm"] { background: #ffffff; border: 1px solid #f0dfd3; border-radius: 18px; padding: 1.2rem 1.4rem; }
    .tip { color: #735f55; font-size: .9rem; margin-top: -.55rem; margin-bottom: 1rem; }
    .result { background: #fff; border-left: 5px solid #e05a33; border-radius: 14px; padding: 1.2rem 1.4rem; box-shadow: 0 5px 22px rgba(102, 61, 38, .08); }
    </style>
    <div class="hero">
      <div class="eyebrow">PANTRY PILOT · AI RECIPE MAKER</div>
      <h1>Turn what you have into dinner.</h1>
      <p>Tell us what’s in your kitchen and get a quick recipe shaped around your cuisine and diet.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.form("recipe_form"):
    ingredients_text = st.text_area(
        "What ingredients do you have?",
        placeholder="e.g. pasta, tomatoes, garlic, spinach",
        height=110,
    )
    st.markdown('<div class="tip">Separate ingredients with commas or put one per line.</div>', unsafe_allow_html=True)

    cuisine_col, diet_col = st.columns(2)
    with cuisine_col:
        cuisine = st.selectbox(
            "Cuisine",
            ["Any cuisine", "Italian", "Indian", "Mexican", "Mediterranean", "Thai", "American"],
        )
    with diet_col:
        diet = st.selectbox(
            "Diet",
            ["No preference", "Vegetarian", "Vegan", "Gluten-free", "Keto", "High-protein"],
        )

    submitted = st.form_submit_button("✨ Create my recipe", use_container_width=True, type="primary")

if submitted:
    ingredients = [item.strip() for item in ingredients_text.replace("\n", ",").split(",")]
    ingredients = [item for item in ingredients if item]

    if not ingredients:
        st.warning("Add at least one ingredient to get started.")
    else:
        with st.spinner("Cooking up an idea..."):
            try:
                recipe = generate_recipe(ingredients, cuisine, diet)
            except Exception as exc:
                st.error(str(exc))
            else:
                st.markdown('<div class="result">', unsafe_allow_html=True)
                st.markdown(recipe)
                st.markdown('</div>', unsafe_allow_html=True)
