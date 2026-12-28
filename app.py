import html
from pathlib import Path
import altair as alt
import streamlit as st
import pandas as pd
import requests
from rysunki import drawing
 
API_URL = "http://127.0.0.1:8000"
 
algorithms = {
    "Hybryda": "hybrid",
    "Content-based": "content",
    "Item-CF": "item_cf",
    "SVD (scikit-learn)": "svd",
    "Popularność": "popular",
}
 
categories = {
    "Wszystkie": None,
    "Telefony": "electronics.telephone",
    "Audio": "electronics.audio",
    "Laptopy": "computers.notebook",
    "Podzespoły": "computers.components",
    "Akcesoria": "computers.peripherals",
    "Biuro": "stationery",
}
 
category_names = {
    "electronics.audio.headphone": ("headphones", "Słuchawki"),
    "electronics.audio.acoustic": ("speaker", "Głośniki"),
    "electronics.audio.microphone": ("microphone", "Mikrofony"),
    "electronics.audio": ("speaker", "Audio"),
    "electronics.telephone": ("phone", "Telefony"),
    "electronics.video.tv": ("tv", "Telewizory"),
    "electronics.video.projector": ("projector", "Projektory"),
    "electronics.video": ("tv", "Wideo"),
    "electronics.camera": ("camera", "Aparaty i kamery"),
    "electronics.tablet": ("tablet", "Tablety"),
    "electronics.clocks": ("watch", "Zegarki"),
    "electronics": ("plug", "Elektronika"),
    "computers.components.videocards": ("gpu", "Karty graficzne"),
    "computers.components.cpu": ("cpu", "Procesory"),
    "computers.components.motherboard": ("motherboard", "Płyty główne"),
    "computers.components.memory": ("memory", "Pamięć RAM"),
    "computers.components.hdd": ("disk", "Dyski"),
    "computers.components.power_supply": ("power", "Zasilacze"),
    "computers.components.cooler": ("cooler", "Chłodzenie"),
    "computers.components": ("motherboard", "Podzespoły"),
    "computers.peripherals.printer": ("printer", "Drukarki"),
    "computers.peripherals.monitor": ("monitor", "Monitory"),
    "computers.peripherals.mouse": ("mouse", "Myszki"),
    "computers.peripherals.keyboard": ("keyboard", "Klawiatury"),
    "computers.peripherals.camera": ("webcam", "Kamery internetowe"),
    "computers.peripherals.joystick": ("gamepad", "Kontrolery do gier"),
    "computers.peripherals.wifi": ("router", "Sprzęt Wi-Fi"),
    "computers.peripherals": ("mouse", "Akcesoria komputerowe"),
    "computers.notebook": ("laptop", "Laptopy"),
    "computers.desktop": ("desktop", "Komputery stacjonarne"),
    "computers.ebooks": ("ebook", "Czytniki e-booków"),
    "computers.network": ("router", "Sprzęt sieciowy"),
    "computers": ("laptop", "Komputery"),
    "stationery.cartrige": ("cartridge", "Tusze i tonery"),
    "stationery": ("pencil", "Artykuły biurowe"),
    "appliances.environment.vacuum": ("vacuum", "Odkurzacze"),
    "appliances": ("washer", "Sprzęt domowy"),
    "furniture": ("chair", "Meble"),
    "auto": ("car", "Motoryzacja"),
    "construction.tools.drill": ("drill", "Wiertarki"),
    "construction.tools.light": ("bulb", "Oświetlenie"),
    "construction": ("drill", "Narzędzia"),
}
 
chart_yellow = "#ffc400"
chart_gray = "#5a5d62"
 
event_names = {"view": "Obejrzane", "cart": "W koszyku", "purchase": "Kupione"}
 
 
def category_info(code):
    while code:
        if code in category_names:
            return category_names[code]
        code = code.rpartition(".")[0]
    return "box", "Inne produkty"
 
 
def brand_name(brand):
    if brand in ("", "unknown"):
        return "Marka nieznana"
    return brand.upper() if len(brand) <= 3 else brand.title()
 
 
def format_price(price):
    return f"{price:,.2f}".replace(",", " ").replace(".", ",")
 
 
def api_get(path, params=None):
    try:
        response = requests.get(f"{API_URL}{path}", params=params)
    except requests.RequestException:
        st.error("Brak odpowiedzi z API. Uruchom je: uvicorn api:app --reload")
        st.stop()
    if response.status_code != 200:
        st.error(f"API zwróciło błąd {response.status_code} dla {path}")
        st.stop()
    return response.json()
 
 
def api_send(method, path, params=None, json=None):
    try:
        response = requests.request(method, f"{API_URL}{path}", params=params, json=json)
    except requests.RequestException:
        st.error("Brak odpowiedzi z API. Uruchom je: uvicorn api:app --reload")
        st.stop()
    if response.status_code != 200:
        st.error(f"API zwróciło błąd {response.status_code} dla {path}")
        st.stop()
 
 
def set_quantity(user_id, product_id, quantity):
    api_send("PUT", f"/cart/{user_id}/{product_id}", params={"quantity": quantity})
 
 
def send_event(user_id, product_id, event_type):
    api_send("POST", "/events", json={"user_id": user_id, "product_id": product_id, "event_type": event_type})
    if event_type == "cart":
        cart = api_get(f"/cart/{user_id}")["cart"]
        quantity = sum(item["quantity"] for item in cart if item["product_id"] == product_id)
        set_quantity(user_id, product_id, quantity + 1)
    if event_type == "purchase":
        set_quantity(user_id, product_id, 0)
    st.rerun()
 
 
def cart_panel(cart, user_id):
    if not cart:
        st.write("Koszyk jest pusty.")
        return
    for item in cart:
        product_id = item["product_id"]
        quantity = item["quantity"]
        category = category_info(item["category_code"])[1]
        st.write(f"**{brand_name(item['brand'])}**, {category}: {format_price(item['price'] * quantity)}")
        with st.container(horizontal=True, vertical_alignment="center"):
            if st.button("−", key=f"basket_less_{product_id}", disabled=quantity == 1):
                set_quantity(user_id, product_id, quantity - 1)
                st.rerun()
            st.markdown(f"{quantity} szt.", width="content")
            if st.button("+", key=f"basket_more_{product_id}"):
                set_quantity(user_id, product_id, quantity + 1)
                st.rerun()
            if st.button("Usuń", key=f"basket_remove_{product_id}"):
                set_quantity(user_id, product_id, 0)
                st.rerun()
    st.divider()
    st.write(f"**Razem: {format_price(sum(item['price'] * item['quantity'] for item in cart))}**")
    if st.button("Kup wszystko", key="basket_buy", type="primary", width="stretch"):
        api_send("POST", f"/cart/{user_id}/buy")
        st.rerun()
 
 
def product_info(product, note=""):
    picture, category = category_info(product["category_code"])
    label = f'<div class="shop-note">{html.escape(note)}</div>' if note else ""
    return (
        f'<div>{drawing(picture)}</div><div><div class="shop-brand">{html.escape(brand_name(product["brand"]))}</div>'
        f'<div class="shop-category">{category}<br>nr {product["product_id"]}</div>'
        f'<div class="shop-price">{format_price(product["price"])}</div>{label}</div>'
    )
 
 
def small_buttons(product_id, place, user_id):
    if st.button("Kup", key=f"{place}_purchase_{product_id}", type="tertiary"):
        send_event(user_id, product_id, "purchase")
    if st.button("Zobacz", key=f"{place}_view_{product_id}", type="tertiary"):
        send_event(user_id, product_id, "view")
 
 
def product_card(product, place, user_id=None):
    product_id = product["product_id"]
    with st.container(key=f"card_{place}_{product_id}", gap="small"):
        st.markdown(f'<div class="shop-card">{product_info(product)}</div>', unsafe_allow_html=True)
        if user_id is None:
            return
        if st.button("Do koszyka", key=f"{place}_cart_{product_id}", type="primary", width="stretch"):
            send_event(user_id, product_id, "cart")
        with st.container(horizontal=True, gap="medium"):
            small_buttons(product_id, place, user_id)
 
 
def product_grid(products, place, columns, user_id=None):
    for start in range(0, len(products), columns):
        with st.container(key=f"grid_{place}_{start}"):
            for column, product in zip(st.columns(columns), products[start:start + columns]):
                with column:
                    product_card(product, place, user_id)
 
 
def product_list(products, place, user_id):
    for product in products:
        product_id = product["product_id"]
        picture, category = category_info(product["category_code"])
        with st.container(key=f"row_{place}_{product_id}"):
            image, name, number, price, buy, more = st.columns([1, 3, 1, 1.6, 1.9, 1.7], vertical_alignment="center")
            image.markdown(drawing(picture), unsafe_allow_html=True)
            name.markdown(
                f"""<div class="shop-brand">{html.escape(brand_name(product["brand"]))}</div>
<div class="shop-category">{category}</div>""",
                unsafe_allow_html=True,
            )
            number.markdown(f'<div class="shop-category">{product_id}</div>', unsafe_allow_html=True)
            price.markdown(f'<div class="shop-price">{format_price(product["price"])}</div>', unsafe_allow_html=True)
            if buy.button("Do koszyka", key=f"{place}_cart_{product_id}", type="primary", width="stretch"):
                send_event(user_id, product_id, "cart")
            with more.container(horizontal=True, gap="small", horizontal_alignment="right"):
                small_buttons(product_id, place, user_id)
 
 
def show_table(headers, rows, marked=None):
    head = "".join(f"<th>{html.escape(name)}</th>" for name in headers)
    body = ""
    for row in rows:
        cells = "".join(f"<td>{html.escape(str(value))}</td>" for value in row)
        body += f'<tr class="{"marked" if row[0] == marked else ""}">{cells}</tr>'
    st.html(f'<table class="shop-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>')
 
 
def history_table(history):
    rows = [
        [
            event_names[event["event_type"]],
            brand_name(event["brand"]),
            category_info(event["category_code"])[1],
            event["product_id"],
            format_price(event["price"]),
        ]
        for event in history
    ]
    show_table(["Zdarzenie", "Marka", "Kategoria", "Nr produktu", "Cena"], rows)
 
 
def product_label(product):
    category = category_info(product["category_code"])[1]
    return f"{brand_name(product['brand'])}, {category}, {format_price(product['price'])} (nr {product['product_id']})"
 
 
def choose_user(index=0):
    user_choice = st.selectbox("Użytkownik", ["Nowy użytkownik"] + api_get("/users")["users"], index=index)
    if user_choice == "Nowy użytkownik":
        return st.number_input("Numer nowego użytkownika", min_value=1, value=1001)
    return user_choice
 
 
def format_result(value, digits):
    return f"{value:.{digits}f}".replace(".", ",")
 
 
def algorithm_chart(values, labels, maximum):
    data = pd.DataFrame({"Algorytm": list(values.keys()), "Wynik": list(values.values()), "Opis": labels})
    base = alt.Chart(data).encode(
        x=alt.X("Wynik:Q", axis=None, scale=alt.Scale(domain=[0, maximum * 1.35])),
        y=alt.Y("Algorytm:N", title=None, sort=None, axis=alt.Axis(labelLimit=200, labelColor="#1a1a1a", labelFontSize=14, ticks=False, domain=False)),
        tooltip=["Algorytm", "Opis"],
    )
    color = alt.condition(alt.datum.Algorytm == "Hybryda", alt.value(chart_yellow), alt.value(chart_gray))
    bars = base.mark_bar(height=16).encode(color=color)
    text = base.mark_text(align="left", dx=7, color="#1a1a1a", fontSize=14).encode(text="Opis:N")
    st.altair_chart((bars + text).properties(height=170))
 
 
def alpha_chart(alpha, column, ticks, digits):
    data = pd.DataFrame({"alpha": alpha.index, "Wynik": alpha[column].values})
    data["Opis"] = [format_result(value, 4) for value in data["Wynik"]]
    comma = f"replace(format(datum.value, '.{digits}f'), '.', ',')"
    base = alt.Chart(data).encode(
        x=alt.X("alpha:Q", title="α", axis=alt.Axis(values=[0, 0.25, 0.5, 0.75, 1], labelExpr="replace(datum.value, '.', ',')", grid=False)),
        y=alt.Y("Wynik:Q", title=None, scale=alt.Scale(domain=[0, ticks[-1]]), axis=alt.Axis(values=ticks, labelExpr=comma)),
        tooltip=[alt.Tooltip("alpha:Q", title="α"), "Opis"],
    )
    best = alt.datum.alpha == 0.25
    line = base.mark_line(color=chart_gray, strokeWidth=2)
    points = base.mark_circle(opacity=1).encode(
        color=alt.condition(best, alt.value(chart_yellow), alt.value(chart_gray)),
        size=alt.condition(best, alt.value(170), alt.value(60)),
    )
    text = base.mark_text(dy=-16, color="#1a1a1a", fontSize=14, fontWeight="bold").encode(text="Opis:N").transform_filter(best)
    st.altair_chart((line + points + text).properties(height=230))
 
 
def compare_for_user():
    left, right = st.columns([1.25, 4.6], gap="large")
    with left:
        user_id = choose_user(index=1)
    history = api_get(f"/history/{user_id}")["history"]
    recs = {}
    for name, key in algorithms.items():
        recs[name] = api_get(f"/recommendations/{user_id}", {"algorithm": key, "k": 10})["recommendations"]
 
    seen = {event["category_code"] for event in history} - {"", "unknown"}
    seen_names = sorted({category_info(code)[1] for code in seen})
    with right:
        st.subheader("Ile z 10 rekomendacji jest z kategorii, które ta osoba już zna?")
        if seen:
            left.markdown("**Znane kategorie**  \n" + "  \n".join(seen_names))
            st.caption(
                "Wykres opisuje jedną osobę i jej 20 ostatnich zdarzeń. Nie mierzy trafności: content-based z założenia "
                "poleca podobne produkty, więc zwykle wypada tu wysoko. Jakość algorytmów pokazują „Wyniki eksperymentów”."
            )
            hits = {name: sum(product["category_code"] in seen for product in products) for name, products in recs.items()}
            labels = [f"{hits[name]} z {len(products)}" if products else "brak rekomendacji" for name, products in recs.items()]
            algorithm_chart(hits, labels, 10)
        else:
            st.info("Brak znanych kategorii w historii tego użytkownika, dlatego wykres się nie pojawi.")
 
    st.subheader("Pierwsze 5 rekomendacji z każdego algorytmu")
    st.caption("Żółta etykieta oznacza produkt, który w swojej piątce ma też inny algorytm.")
    shown = {name: [product["product_id"] for product in products[:5]] for name, products in recs.items()}
    with st.container(key="grid_compare"):
        for column, (name, products) in zip(st.columns(len(recs)), recs.items()):
            with column:
                st.markdown(f'<div class="shop-column">{name}</div>', unsafe_allow_html=True)
                if not products:
                    st.info("Brak rekomendacji. Ten algorytm nie zna jeszcze tej osoby (zimny start).")
                for product in products[:5]:
                    others = [other for other in shown if other != name and product["product_id"] in shown[other]]
                    note = f"też {', '.join(others)}" if others else ""
                    st.markdown(f'<div class="shop-item">{product_info(product, note)}</div>', unsafe_allow_html=True)
 
 
@st.cache_resource
def load_results():
    comparison = pd.read_csv("results/porownanie.csv", index_col=0)
    alpha = pd.read_csv("results/alpha.csv", index_col=0)
    groups = pd.read_csv("results/grupy.csv", index_col=0)
    return comparison, alpha, groups
 
 
def show_results():
    comparison, alpha, groups = load_results()
 
    st.subheader("Porównanie 5 algorytmów (K = 10)")
    rows = [
        [name] + [format_result(row[column], 4) for column in ["precision", "recall", "hit_rate", "coverage"]] + [format_result(row["time"], 1)]
        for name, row in comparison.iterrows()
    ]
    show_table(["Algorytm", "Precision", "Recall", "HitRate", "Coverage", "Czas (s)"], rows, marked="Hybryda")
 
    st.subheader("Precision i Recall")
    for column, name, title in zip(st.columns(2, gap="large"), ["precision", "recall"], ["Precision@10", "Recall@10"]):
        with column:
            st.markdown(f"**{title}**")
            algorithm_chart(comparison[name].to_dict(), [format_result(value, 4) for value in comparison[name]], comparison[name].max())
 
    st.subheader("Wpływ α na hybrydę")
    st.caption("α to waga działań innych użytkowników. Żółty punkt to wybrana wartość 0,25.")
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("**Precision@10**")
        alpha_chart(alpha, "precision", [0, 0.003, 0.006, 0.009, 0.012], 3)
    with right:
        st.markdown("**HitRate@10**")
        alpha_chart(alpha, "hit_rate", [0, 0.02, 0.04, 0.06, 0.08, 0.1], 2)
 
    st.subheader("HitRate@10 w grupach aktywności")
    for column, group in zip(st.columns(3, gap="large"), ["1-2", "3-9", "10+"]):
        with column:
            st.markdown(f"**Liczba produktów w historii: {group.replace('-', '–')}**")
            algorithm_chart(groups.loc[group].to_dict(), [format_result(value, 3) for value in groups.loc[group]], groups.max().max())
 
    st.subheader("Wnioski")
    st.markdown("Popularność osiągnęła najwyższą trafność rekomendacji, natomiast hybryda stanowi dobry kompromis pomiędzy trafnością a różnorodnością.")
    st.markdown("SVD wyraźnie poprawia wyniki wraz ze wzrostem liczby interakcji użytkownika, podczas gdy Item-CF traci skuteczność.")
    st.markdown("Najlepszą wartością parametru α dla hybrydy okazało się 0,25.")
 
 
st.set_page_config(page_title="System rekomendacji", layout="wide")
st.html(Path("style.css"))
 
with st.container(key="menu"):
    view = st.radio(
        "Widok",
        ["Sklep", "Polecane dla ciebie", "Podobne produkty", "Porównanie algorytmów"],
        horizontal=True,
        label_visibility="collapsed",
    )
 
if view != "Sklep":
    with st.container(key="topbar"):
        st.markdown('<div class="shop-logo">System rekomendacji produktów</div>', unsafe_allow_html=True)
 
if view == "Sklep":
    with st.container(key="topbar"):
        logo, client, basket = st.columns([4.4, 3.2, 1.6], gap="medium", vertical_alignment="center")
        logo.markdown('<div class="shop-logo">Sklep z elektroniką</div>', unsafe_allow_html=True)
        user_id = client.number_input("Numer klienta", min_value=1, value=2001)
        history = api_get(f"/history/{user_id}")["history"]
        cart = api_get(f"/cart/{user_id}")["cart"]
        count = sum(item["quantity"] for item in cart)
        with basket.popover(f"Koszyk ({count})", width="stretch"):
            cart_panel(cart, user_id)
 
    left, right = st.columns([1, 5.2], gap="large")
    with left, st.container(key="categories"):
        category_name = st.radio("Kategorie", list(categories.keys()), key="shop_category", width="stretch")
 
    shop = api_get("/products", {"category": categories[category_name], "limit": 12})["products"]
    recs = api_get(f"/recommendations/{user_id}", {"algorithm": "hybrid", "k": 5})["recommendations"]
 
    with right:
        st.subheader("Polecane dla Ciebie")
        if not history:
            st.caption("Nie masz jeszcze zdarzeń, dlatego widzisz najpopularniejsze produkty.")
        product_grid(recs, "recs", 5, user_id)
 
        st.subheader("Produkty" if category_name == "Wszystkie" else category_name)
        if not shop:
            st.info("Brak produktów w tej kategorii.")
        product_list(shop, "shop", user_id)
 
        st.subheader("Twoje ostatnie zdarzenia")
        if history:
            history_table(history[:5])
        else:
            st.info("Brak zdarzeń. Kliknij Zobacz, Do koszyka albo Kup przy dowolnym produkcie.")
 
elif view == "Polecane dla ciebie":
    left, right = st.columns([1, 4.2], gap="large")
    with left:
        user_id = choose_user()
        algo_name = st.selectbox("Algorytm", list(algorithms.keys()))
        category_name = st.selectbox("Kategoria", list(categories.keys()))
        min_price = st.number_input("Cena od", min_value=0.0, value=None)
        max_price = st.number_input("Cena do", min_value=0.0, value=None)
        k = st.slider("Liczba rekomendacji", 1, 20, 10)
 
    params = {
        "algorithm": algorithms[algo_name],
        "k": k,
        "category": categories[category_name],
        "min_price": min_price,
        "max_price": max_price,
    }
    recs = api_get(f"/recommendations/{user_id}", params)["recommendations"]
    history = api_get(f"/history/{user_id}")["history"]
 
    with right:
        st.subheader(f"Rekomendacje: {algo_name}")
        if recs:
            st.caption("Przyciski na kartach symulują zdarzenia tego użytkownika.")
            product_grid(recs, "user", 5, user_id)
        else:
            st.warning("Brak produktów dla tych ustawień.")
 
        st.subheader("Historia (20 ostatnich zdarzeń)")
        if history:
            history_table(history)
        else:
            st.info("Ten użytkownik nie ma jeszcze żadnych zdarzeń.")
 
elif view == "Podobne produkty":
    products = api_get("/products", {"limit": 50})["products"]
 
    left, right = st.columns([1, 4.2], gap="large")
    with left:
        product_choice = st.selectbox("Produkt", products, format_func=product_label)
        k = st.slider("Liczba rekomendacji", 1, 20, 10)
        product_card(product_choice, "chosen")
 
    product_id = product_choice["product_id"]
    cf = api_get(f"/similar/{product_id}", {"algorithm": "item_cf", "k": k})["similar"]
    cb = api_get(f"/similar/{product_id}", {"algorithm": "content", "k": k})["similar"]
 
    with right:
        st.subheader("Inni klienci oglądali też")
        st.caption("Item-CF: produkty, które łączą działania tych samych klientów.")
        product_grid(cf, "cf", 5)
 
        st.subheader("Podobne cechy")
        st.caption("Content-based: podobna kategoria, marka i cena.")
        product_grid(cb, "cb", 5)
 
else:
    with st.container(key="part"):
        part = st.radio(
            "Część", ["Dla użytkownika", "Wyniki eksperymentów"], horizontal=True, key="compare_part", label_visibility="collapsed"
        )
    if part == "Dla użytkownika":
        compare_for_user()
    else:
        show_results()
 