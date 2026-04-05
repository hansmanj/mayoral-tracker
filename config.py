SOURCE_REGISTRY = [
    {"id": "gothamist",  "label": "Gothamist",      "color": "bg-orange-100 text-orange-800"},
    {"id": "thecity",    "label": "The City",         "color": "bg-blue-100 text-blue-800"},
    {"id": "nytimes",    "label": "NY Times",         "color": "bg-gray-100 text-gray-800"},
    {"id": "citystate",  "label": "City & State",     "color": "bg-yellow-100 text-yellow-800"},
    {"id": "oasas",      "label": "OASAS",            "color": "bg-pink-100 text-pink-800"},
    {"id": "mayor",      "label": "Mayor's Office",   "color": "bg-emerald-100 text-emerald-800"},
    {"id": "dhs",        "label": "NYC DHS",          "color": "bg-violet-100 text-violet-800"},
    {"id": "omh",        "label": "NYS OMH",          "color": "bg-rose-100 text-rose-800"},
    # NYC DOHMH removed: page is JS-rendered and not scrapeable without a headless browser
]

SOURCE_MAP = {s["id"]: s for s in SOURCE_REGISTRY}
