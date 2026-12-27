BRAND_EMBLEM_SVG = (
    '<svg viewBox="0 0 36 36" width="38" height="38" aria-hidden="true">'
    '<rect x="1.5" y="1.5" width="33" height="33" rx="8" fill="#E7F2F0" stroke="#0F5C52" stroke-width="1.8"/>'
    '<path d="M11.5 24.5V15M16 24.5V11M20.5 24.5V13M25 24.5V16.5'
    'M11.5 19.5C11.5 24.2 14.3 26.8 18.2 26.8C22.1 26.8 25 24.2 25 19.5" '
    'stroke="#0F5C52" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
    '</svg>'
)

CATEGORIES = ["Semua", "Vokal", "Genggaman", "Jari Terbuka", "Telunjuk & Jempol"]

SIBI_GUIDE: dict[str, dict] = {
    "A": {
        "category": "Vokal",
        "summary": "Genggaman tertutup dengan ibu jari tegak di samping telunjuk.",
        "steps": [
            "Tekuk keempat jari (telunjuk, tengah, manis, kelingking) ke arah telapak tangan.",
            "Rapatkan ibu jari secara lurus dan tegak di sisi luar jari telunjuk.",
            "Arahkan telapak tangan lurus menghadap kamera.",
        ],
        "confused_with": ["S", "T"],
    },
    "B": {
        "category": "Jari Terbuka",
        "summary": "Empat jari tegak lurus rapat dengan ibu jari dilipat melintang.",
        "steps": [
            "Luruskan dan rapatkan keempat jari ke atas.",
            "Lipat ibu jari secara mendatar melintasi bagian depan telapak tangan.",
            "Hadapkan telapak tangan penuh ke depan.",
        ],
        "confused_with": ["D"],
    },
    "C": {
        "category": "Jari Terbuka",
        "summary": "Keempat jari dan ibu jari melengkung membentuk huruf C.",
        "steps": [
            "Posisikan tangan sedikit menyamping agar profil lengkungan terlihat jelas.",
            "Lengkungkan keempat jari bersamaan menyerupai busur atas huruf C.",
            "Lengkungkan ibu jari di bawah sehingga menyisakan celah terbuka di tengah.",
        ],
        "confused_with": ["O"],
    },
    "D": {
        "category": "Telunjuk & Jempol",
        "summary": "Telunjuk lurus ke atas, tiga jari lain melingkar menyentuh jempol.",
        "steps": [
            "Angkat jari telunjuk lurus vertikal ke atas.",
            "Pertemukan ujung ibu jari dengan ujung jari tengah, manis, dan kelingking membentuk lingkaran.",
            "Jaga agar lengan tetap stabil menghadap depan.",
        ],
        "confused_with": ["B", "K"],
    },
    "E": {
        "category": "Vokal",
        "summary": "Keempat ujung jari menekuk ke dalam di atas ibu jari yang dilipat.",
        "steps": [
            "Lipat ibu jari secara horizontal menempel pada telapak tangan.",
            "Tekuk keempat jari di atas ibu jari hingga ujung jari menyentuh sisi atas jempol.",
            "Arahkan bagian dalam genggaman menghadap ke depan.",
        ],
        "confused_with": ["S"],
    },
    "F": {
        "category": "Jari Terbuka",
        "summary": "Telunjuk dan jempol membentuk lingkaran, tiga jari lainnya tegak.",
        "steps": [
            "Tempelkan ujung jari telunjuk dan ujung ibu jari hingga membentuk lingkaran.",
            "Luruskan dan sedikit renggangkan jari tengah, manis, dan kelingking ke atas.",
            "Hadapkan telapak tangan ke arah kamera.",
        ],
        "confused_with": ["W"],
    },
    "G": {
        "category": "Telunjuk & Jempol",
        "summary": "Telunjuk menunjuk mendatar ke samping sejajar dengan ibu jari.",
        "steps": [
            "Putar pergelangan tangan menyamping.",
            "Luruskan jari telunjuk sejajar secara horizontal dengan ibu jari di bawahnya.",
            "Tekuk jari tengah, manis, dan kelingking rapat ke telapak tangan.",
        ],
        "confused_with": ["H", "Q"],
    },
    "H": {
        "category": "Telunjuk & Jempol",
        "summary": "Telunjuk dan jari tengah menunjuk mendatar rapat ke samping.",
        "steps": [
            "Luruskan dan rapatkan jari telunjuk serta jari tengah ke arah samping.",
            "Tekuk jari manis dan kelingking ke telapak tangan, tahan dengan ibu jari.",
            "Pastikan punggung atau sisi telapak sejajar dengan bidang horizontal.",
        ],
        "confused_with": ["G"],
    },
    "I": {
        "category": "Vokal",
        "summary": "Kelingking tegak lurus ke atas sementara jari lainnya menggenggam.",
        "steps": [
            "Genggam jari telunjuk, tengah, dan manis ke telapak tangan.",
            "Kunci ketiga jari tersebut dengan ibu jari yang melintang di depannya.",
            "Luruskan jari kelingking tegak vertikal ke atas.",
        ],
        "confused_with": ["Y"],
    },
    "K": {
        "category": "Telunjuk & Jempol",
        "summary": "Telunjuk dan jari tengah membentuk huruf V dengan jempol di tengah.",
        "steps": [
            "Angkat telunjuk lurus ke atas dan arahkan jari tengah sedikit miring ke depan.",
            "Selipkan ibu jari di antara pangkal telunjuk dan jari tengah.",
            "Tekuk jari manis dan kelingking ke telapak tangan.",
        ],
        "confused_with": ["V", "U"],
    },
    "L": {
        "category": "Telunjuk & Jempol",
        "summary": "Telunjuk tegak dan ibu jari terentang membentuk sudut siku-siku.",
        "steps": [
            "Luruskan jari telunjuk ke atas dan bentangkan ibu jari ke samping hingga membentuk huruf L.",
            "Tekuk jari tengah, manis, dan kelingking rapat ke dalam telapak.",
            "Hadapkan telapak tangan penuh ke depan.",
        ],
        "confused_with": ["G"],
    },
    "M": {
        "category": "Genggaman",
        "summary": "Genggaman tertutup dengan ibu jari terselip di bawah tiga jari.",
        "steps": [
            "Lipat ibu jari melintang ke arah pangkal kelingking.",
            "Tekuk jari telunjuk, tengah, dan manis menutupi ibu jari.",
            "Biarkan ujung ibu jari sedikit tampak di antara jari manis dan kelingking.",
        ],
        "confused_with": ["N", "S"],
    },
    "N": {
        "category": "Genggaman",
        "summary": "Genggaman tertutup dengan ibu jari terselip di bawah dua jari.",
        "steps": [
            "Lipat ibu jari ke dalam telapak tangan.",
            "Tekuk jari telunjuk dan jari tengah menutupi bagian atas ibu jari.",
            "Ujung ibu jari tampak sedikit di antara jari tengah dan jari manis.",
        ],
        "confused_with": ["M", "T"],
    },
    "O": {
        "category": "Vokal",
        "summary": "Semua ujung jari melengkung menyentuh ibu jari membentuk lingkaran.",
        "steps": [
            "Lengkungkan keempat jari dan ibu jari secara merata.",
            "Pertemukan seluruh ujung jari dengan ujung ibu jari membentuk huruf O.",
            "Posisikan tangan sedikit menyerong agar ruang lingkaran terlihat jelas.",
        ],
        "confused_with": ["C"],
    },
    "P": {
        "category": "Telunjuk & Jempol",
        "summary": "Bentuk mirip huruf K tetapi diarahkan menunjuk miring ke bawah.",
        "steps": [
            "Bentuk posisi jari seperti huruf K (telunjuk, jari tengah, dan ibu jari di antaranya).",
            "Putar pergelangan tangan ke bawah sehingga telunjuk mengarah miring ke bawah.",
            "Tampilkan sisi tangan agar siluet jari terlihat tegas.",
        ],
        "confused_with": ["Q", "K"],
    },
    "Q": {
        "category": "Telunjuk & Jempol",
        "summary": "Bentuk mirip huruf G dengan telunjuk dan jempol mengarah ke bawah.",
        "steps": [
            "Luruskan jari telunjuk dan ibu jari secara sejajar namun saling berjarak.",
            "Arahkan keduanya tegak lurus atau sedikit miring ke bawah.",
            "Lipat tiga jari sisanya rapat ke dalam telapak tangan.",
        ],
        "confused_with": ["P", "G"],
    },
    "R": {
        "category": "Jari Terbuka",
        "summary": "Telunjuk dan jari tengah saling menyilang tegak ke atas.",
        "steps": [
            "Luruskan jari telunjuk dan jari tengah ke atas.",
            "Silangkan jari tengah sedikit ke belakang jari telunjuk.",
            "Tekuk jari manis dan kelingking lalu tahan dengan ibu jari.",
        ],
        "confused_with": ["U", "V"],
    },
    "S": {
        "category": "Genggaman",
        "summary": "Genggaman rapat dengan ibu jari melintang di depan jari-jari.",
        "steps": [
            "Kepalkan keempat jari dengan rapat menghadap ke depan.",
            "Lipat ibu jari melintang di depan ruas tengah jari telunjuk dan tengah.",
            "Berbeda dengan huruf A, ibu jari tidak menempel di sisi samping.",
        ],
        "confused_with": ["A", "M", "E"],
    },
    "T": {
        "category": "Genggaman",
        "summary": "Genggaman dengan ibu jari terselip di antara telunjuk dan jari tengah.",
        "steps": [
            "Selipkan ibu jari tepat di antara jari telunjuk dan jari tengah.",
            "Tutup kepalan keempat jari hingga ujung ibu jari tampak di sela jari.",
            "Arahkan kepalan menghadap lurus ke depan.",
        ],
        "confused_with": ["N", "S", "A"],
    },
    "U": {
        "category": "Vokal",
        "summary": "Telunjuk dan jari tengah tegak rapat lurus ke atas.",
        "steps": [
            "Angkat dan rapatkan jari telunjuk serta jari tengah secara lurus vertikal.",
            "Tekuk jari manis dan kelingking ke dalam telapak tangan.",
            "Tahan jari yang tertekuk dengan ibu jari.",
        ],
        "confused_with": ["V", "R"],
    },
    "V": {
        "category": "Jari Terbuka",
        "summary": "Telunjuk dan jari tengah terbuka tegak membentuk huruf V.",
        "steps": [
            "Luruskan jari telunjuk dan jari tengah ke atas sambil merenggangkannya.",
            "Lipat jari manis dan kelingking rapat ke telapak tangan.",
            "Kunci kedua jari yang tertekuk dengan ibu jari.",
        ],
        "confused_with": ["U", "K"],
    },
    "W": {
        "category": "Jari Terbuka",
        "summary": "Tiga jari (telunjuk, tengah, manis) terbuka membentuk huruf W.",
        "steps": [
            "Luruskan dan renggangkan jari telunjuk, tengah, dan manis ke atas.",
            "Tekuk jari kelingking ke telapak tangan dan tahan dengan ibu jari.",
            "Hadapkan telapak tangan menghadap penuh ke kamera.",
        ],
        "confused_with": ["V", "F"],
    },
    "X": {
        "category": "Telunjuk & Jempol",
        "summary": "Telunjuk menekuk menyerupai kait, tiga jari lain menggenggam.",
        "steps": [
            "Kepalkan jari tengah, manis, dan kelingking lalu kunci dengan ibu jari.",
            "Angkat jari telunjuk namun tekuk kedua ruas atasnya seperti bentuk kait.",
            "Putar sedikit agar lengkungan kait mudah terlihat.",
        ],
        "confused_with": ["D"],
    },
    "Y": {
        "category": "Jari Terbuka",
        "summary": "Ibu jari dan kelingking terentang, tiga jari tengah terlipat.",
        "steps": [
            "Rentangkan ibu jari dan jari kelingking ke arah luar secara seimbang.",
            "Tekuk jari telunjuk, tengah, dan manis rapat ke telapak tangan.",
            "Hadapkan telapak tangan lurus ke arah kamera.",
        ],
        "confused_with": ["I"],
    },
}

_HAND_SPECS = {
    "A": {"thumb": "up", "index": "curl", "middle": "curl", "ring": "curl", "pinky": "curl", "accent": {"thumb"}},
    "B": {"thumb": "across", "index": "up", "middle": "up", "ring": "up", "pinky": "up", "accent": {"index", "middle", "ring", "pinky"}},
    "C": {"side": "C", "accent": {"index", "thumb"}},
    "D": {"thumb": "touch", "index": "up", "middle": "curl", "ring": "curl", "pinky": "curl", "accent": {"index"}},
    "E": {"thumb": "across", "index": "half", "middle": "half", "ring": "half", "pinky": "half", "accent": {"thumb"}},
    "F": {"thumb": "touch", "index": "curl", "middle": "up", "ring": "up", "pinky": "up", "spread": True, "circle": True, "accent": {"middle", "ring", "pinky"}},
    "G": {"side": "G", "accent": {"index", "thumb"}},
    "H": {"side": "H", "accent": {"index", "middle"}},
    "I": {"thumb": "across", "index": "curl", "middle": "curl", "ring": "curl", "pinky": "up", "accent": {"pinky"}},
    "K": {"thumb": "between", "index": "up", "middle": "up", "ring": "curl", "pinky": "curl", "spread": True, "accent": {"index", "middle", "thumb"}},
    "L": {"thumb": "out", "index": "up", "middle": "curl", "ring": "curl", "pinky": "curl", "accent": {"index", "thumb"}},
    "M": {"thumb": "tuck", "index": "curl", "middle": "curl", "ring": "curl", "pinky": "curl", "accent": {"thumb"}},
    "N": {"thumb": "tuck", "index": "curl", "middle": "curl", "ring": "curl", "pinky": "curl", "accent": {"thumb"}},
    "O": {"side": "O", "accent": {"index", "thumb"}},
    "P": {"side": "P", "accent": {"index", "middle"}},
    "Q": {"side": "Q", "accent": {"index", "thumb"}},
    "R": {"thumb": "across", "index": "up", "middle": "up", "ring": "curl", "pinky": "curl", "cross": True, "accent": {"index", "middle"}},
    "S": {"thumb": "across", "index": "curl", "middle": "curl", "ring": "curl", "pinky": "curl", "accent": {"thumb"}},
    "T": {"thumb": "between", "index": "curl", "middle": "curl", "ring": "curl", "pinky": "curl", "accent": {"thumb"}},
    "U": {"thumb": "across", "index": "up", "middle": "up", "ring": "curl", "pinky": "curl", "accent": {"index", "middle"}},
    "V": {"thumb": "across", "index": "up", "middle": "up", "ring": "curl", "pinky": "curl", "spread": True, "accent": {"index", "middle"}},
    "W": {"thumb": "across", "index": "up", "middle": "up", "ring": "up", "pinky": "curl", "spread": True, "accent": {"index", "middle", "ring"}},
    "X": {"thumb": "across", "index": "half", "middle": "curl", "ring": "curl", "pinky": "curl", "hook": True, "accent": {"index"}},
    "Y": {"thumb": "out", "index": "curl", "middle": "curl", "ring": "curl", "pinky": "up", "accent": {"thumb", "pinky"}},
}


def render_sibi_svg(letter: str) -> str:
    """Bangun ilustrasi anatomi garis SVG untuk 24 huruf statis SIBI."""
    key = letter.upper()
    spec = _HAND_SPECS.get(key, _HAND_SPECS["A"])
    ink = "#263238"
    skin = "#EDE7E1"
    afill = "#D5EAE6"
    astroke = "#0F5C52"
    accent = spec["accent"]

    def fill_of(part: str) -> str:
        return afill if part in accent else skin

    def stroke_of(part: str) -> str:
        return astroke if part in accent else ink

    side = spec.get("side")
    if side == "C":
        return (
            f'<svg viewBox="0 0 120 120" role="img" aria-label="Ilustrasi huruf C">'
            f'<path d="M54 106 V86 C40 84 31 74 31 59 C31 39 45 25 65 25 C77 25 87 30 92 38 '
            f'C94 42 91 47 86 47 C82 47 79 44 76 41 C72 37 67 36 61 36 C50 36 44 46 44 58 '
            f'C44 68 50 75 60 76 C69 77 77 73 82 67 C85 63 91 63 94 67 C97 71 96 76 92 80 '
            f'C85 88 76 92 66 93 V106 Z" fill="{afill}" stroke="{astroke}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'</svg>'
        )
    if side == "O":
        return (
            f'<svg viewBox="0 0 120 120" role="img" aria-label="Ilustrasi huruf O">'
            f'<path d="M53 106 V87 C38 83 30 71 30 56 C30 37 44 25 62 25 C80 25 92 38 92 56 '
            f'C92 73 81 85 67 88 V106 Z" fill="{afill}" stroke="{astroke}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<ellipse cx="61" cy="56" rx="18" ry="19" fill="#FFFFFF" stroke="{astroke}" stroke-width="2.2"/>'
            f'</svg>'
        )
    if side in ("G", "H", "P", "Q"):
        rot = "rotate(115 60 58)" if side == "P" else ("rotate(90 60 58)" if side == "Q" else "rotate(0 60 58)")
        extra = ""
        if side in ("H", "P"):
            extra += f'<rect x="54" y="53" width="40" height="11" rx="5.5" fill="{afill}" stroke="{astroke}" stroke-width="2.2"/>'
        if side in ("G", "Q"):
            extra += f'<rect x="50" y="62" width="34" height="11" rx="5.5" fill="{afill}" stroke="{astroke}" stroke-width="2.2"/>'
        if side == "P":
            extra += f'<rect x="44" y="64" width="24" height="10" rx="5" fill="{afill}" stroke="{astroke}" stroke-width="2"/>'
        return (
            f'<svg viewBox="0 0 120 120" role="img" aria-label="Ilustrasi huruf {key}">'
            f'<g transform="{rot}">'
            f'<rect x="24" y="45" width="38" height="36" rx="10" fill="{skin}" stroke="{ink}" stroke-width="2.2"/>'
            f'<rect x="54" y="41" width="44" height="12" rx="6" fill="{afill}" stroke="{astroke}" stroke-width="2.2"/>'
            f'{extra}'
            f'<path d="M52 72 Q60 72 60 79 Q60 83 52 83" fill="{skin}" stroke="{ink}" stroke-width="2"/>'
            f'<path d="M24 52 H12 V74 H24" fill="{skin}" stroke="{ink}" stroke-width="2" stroke-linejoin="round"/>'
            f'</g></svg>'
        )

    spread = spec.get("spread", False)
    cross = spec.get("cross", False)
    fingers = [
        ("index", 37, 12, 22, -10 if spread else 0),
        ("middle", 51, 12, 16, -14 if cross else (-1 if (spread and spec["middle"] == "up" and spec["ring"] == "up") else (10 if spread else 0))),
        ("ring", 65, 11.5, 22, 12 if spread else 0),
        ("pinky", 78.5, 10, 32, 18 if spread else 0),
    ]
    order = ["pinky", "ring", "middle", "index"] if cross else ["index", "middle", "ring", "pinky"]
    fmap = {f[0]: f for f in fingers}

    parts = [
        f'<path d="M44 108 V92 H76 V108 Z" fill="{skin}" stroke="{ink}" stroke-width="2.2" stroke-linejoin="round"/>'
    ]
    for name in order:
        _, x, w, up_y, ang = fmap[name]
        pose = spec[name]
        ff, fs = fill_of(name), stroke_of(name)
        if pose == "up":
            rot = 9 if (cross and name == "index") else ang
            xoff = -8 if (cross and name == "middle") else 0
            parts.append(
                f'<rect x="{x + xoff}" y="{up_y}" width="{w}" height="{62 - up_y}" rx="{w / 2}" '
                f'fill="{ff}" stroke="{fs}" stroke-width="2.2" transform="rotate({rot} {x + w / 2} 58)"/>'
            )
        elif pose == "half":
            if spec.get("hook") and name == "index":
                parts.append(
                    f'<path d="M38 60 V36 C38 26 52 26 52 38 V44 C52 47 47 48 46 44 V39 '
                    f'C46 34 44 34 44 39 V60 Z" fill="{ff}" stroke="{fs}" stroke-width="2.2" stroke-linejoin="round"/>'
                )
            else:
                parts.append(
                    f'<rect x="{x}" y="44" width="{w}" height="22" rx="{w / 2}" fill="{ff}" stroke="{fs}" stroke-width="2.2"/>'
                )

    parts.append(
        f'<path d="M36 60 C36 53 41 51 48 51 H78 C85 51 89 55 89 63 V76 C89 89 79 97 62 97 '
        f'C46 97 36 88 36 74 Z" fill="{skin}" stroke="{ink}" stroke-width="2.2" stroke-linejoin="round"/>'
    )
    for name, x, w, _, _ in fingers:
        if spec[name] == "curl":
            cf = afill if (key == "F" and name == "index") else skin
            cs = astroke if (key == "F" and name == "index") else ink
            parts.append(
                f'<rect x="{x}" y="49" width="{w}" height="20" rx="5.5" fill="{cf}" stroke="{cs}" stroke-width="2.1"/>'
            )

    thumb = spec["thumb"]
    tf, ts = fill_of("thumb"), stroke_of("thumb")
    if thumb == "up":
        parts.append(f'<rect x="23" y="39" width="13" height="36" rx="6.5" fill="{tf}" stroke="{ts}" stroke-width="2.2" transform="rotate(-8 29 70)"/>')
    elif thumb == "out":
        parts.append(f'<rect x="13" y="64" width="34" height="13" rx="6.5" fill="{tf}" stroke="{ts}" stroke-width="2.2" transform="rotate(-12 38 70)"/>')
    elif thumb == "across":
        parts.append(f'<rect x="33" y="62" width="40" height="12" rx="6" fill="{tf}" stroke="{ts}" stroke-width="2.2"/>')
    elif thumb == "touch":
        parts.append(f'<path d="M34 75 C24 68 29 53 45 55 C56 56 62 61 62 67" fill="none" stroke="{ts}" stroke-width="10" stroke-linecap="round"/>')
        parts.append(f'<path d="M34 75 C24 68 29 53 45 55 C56 56 62 61 62 67" fill="none" stroke="{tf}" stroke-width="5.8" stroke-linecap="round"/>')
        if spec.get("circle"):
            parts.append(f'<circle cx="43" cy="59" r="6" fill="#FFFFFF" stroke="{astroke}" stroke-width="2"/>')
    elif thumb == "between":
        bx = 45 if key == "T" else 49
        by = 47 if key == "K" else 54
        parts.append(f'<rect x="{bx}" y="{by}" width="11" height="22" rx="5.5" fill="{tf}" stroke="{ts}" stroke-width="2.2"/>')
    elif thumb == "tuck":
        cx = 75 if key == "M" else 62
        parts.append(f'<circle cx="{cx}" cy="68" r="5.5" fill="{afill}" stroke="{astroke}" stroke-width="2.2"/>')
        parts.append(f'<path d="M35 72 H72" stroke="{astroke}" stroke-width="1.6" stroke-dasharray="3 3" opacity="0.7"/>')

    if key == "E":
        parts.append(f'<path d="M39 58 H86" stroke="{ink}" stroke-width="1.6" stroke-linecap="round" opacity="0.55"/>')

    return f'<svg viewBox="0 0 120 120" role="img" aria-label="Ilustrasi huruf {key}">{"".join(parts)}</svg>'