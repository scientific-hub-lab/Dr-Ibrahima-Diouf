"""Met à jour statistiques.html à partir de GoatCounter (site et tableaux de bord Hugging Face).
Lancé par .github/workflows/statistiques.yml. Secret nécessaire : GOATCOUNTER_TOKEN (droit « Read statistics »)."""
import glob, collections, datetime as dt, html as H, json, os, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from zoneinfo import ZoneInfo

PAGE = "statistiques.html"
PAGE_EN = "statistics.html"
DONNEES = {}
GC = os.environ.get("GOATCOUNTER_URL", "https://ibrahimadiouf.goatcounter.com")
HFAPI = os.environ.get("HF_URL", "https://huggingface.co")
HF = "https://huggingface.co/spaces/idiouf/"
TOKEN = os.environ.get("GOATCOUNTER_TOKEN", "").strip()
DEBUT = "2026-12-27T00:00:00Z"
IGNORES = {"Reussir-au-Lycee-Coffre"}
PAYS = json.loads(r'''{"AC": "Île de l'Ascension", "AD": "Andorre", "AE": "Émirats arabes unis", "AF": "Afghanistan", "AG": "Antigua-et-Barbuda", "AI": "Anguilla", "AL": "Albanie", "AM": "Arménie", "AO": "Angola", "AQ": "Antarctique", "AR": "Argentine", "AS": "Samoa américaines", "AT": "Autriche", "AU": "Australie", "AW": "Aruba", "AX": "Îles Åland", "AZ": "Azerbaïdjan", "BA": "Bosnie-Herzégovine", "BB": "Barbade", "BD": "Bangladesh", "BE": "Belgique", "BF": "Burkina Faso", "BG": "Bulgarie", "BH": "Bahreïn", "BI": "Burundi", "BJ": "Bénin", "BL": "Saint-Barthélemy", "BM": "Bermudes", "BN": "Brunei", "BO": "Bolivie", "BQ": "Pays-Bas caribéens", "BR": "Brésil", "BS": "Bahamas", "BT": "Bhoutan", "BV": "Île Bouvet", "BW": "Botswana", "BY": "Biélorussie", "BZ": "Belize", "CA": "Canada", "CC": "Îles Cocos", "CD": "RD Congo", "CF": "République centrafricaine", "CG": "Congo-Brazzaville", "CH": "Suisse", "CI": "Côte d'Ivoire", "CK": "Îles Cook", "CL": "Chili", "CM": "Cameroun", "CN": "Chine", "CO": "Colombie", "CP": "Île Clipperton", "CR": "Costa Rica", "CU": "Cuba", "CV": "Cap-Vert", "CW": "Curaçao", "CX": "Île Christmas", "CY": "Chypre", "CZ": "Tchéquie", "DE": "Allemagne", "DG": "Diego Garcia", "DJ": "Djibouti", "DK": "Danemark", "DM": "Dominique", "DO": "République dominicaine", "DZ": "Algérie", "EA": "Ceuta et Melilla", "EC": "Équateur", "EE": "Estonie", "EG": "Égypte", "EH": "Sahara occidental", "ER": "Érythrée", "ES": "Espagne", "ET": "Éthiopie", "EU": "Union européenne", "EZ": "zone euro", "FI": "Finlande", "FJ": "Fidji", "FK": "Îles Malouines", "FM": "Micronésie", "FO": "Îles Féroé", "FR": "France", "GA": "Gabon", "GB": "Royaume-Uni", "GD": "Grenade", "GE": "Géorgie", "GF": "Guyane française", "GG": "Guernesey", "GH": "Ghana", "GI": "Gibraltar", "GL": "Groenland", "GM": "Gambie", "GN": "Guinée", "GP": "Guadeloupe", "GQ": "Guinée équatoriale", "GR": "Grèce", "GS": "Géorgie du Sud-et-les Îles Sandwich du Sud", "GT": "Guatemala", "GU": "Guam", "GW": "Guinée-Bissau", "GY": "Guyana", "HK": "R.A.S. chinoise de Hong Kong", "HM": "Îles Heard-et-MacDonald", "HN": "Honduras", "HR": "Croatie", "HT": "Haïti", "HU": "Hongrie", "IC": "Îles Canaries", "ID": "Indonésie", "IE": "Irlande", "IL": "Israël", "IM": "Île de Man", "IN": "Inde", "IO": "Territoire britannique de l'océan Indien", "IQ": "Irak", "IR": "Iran", "IS": "Islande", "IT": "Italie", "JE": "Jersey", "JM": "Jamaïque", "JO": "Jordanie", "JP": "Japon", "KE": "Kenya", "KG": "Kirghizstan", "KH": "Cambodge", "KI": "Kiribati", "KM": "Comores", "KN": "Saint-Christophe-et-Niévès", "KP": "Corée du Nord", "KR": "Corée du Sud", "KW": "Koweït", "KY": "Îles Caïmans", "KZ": "Kazakhstan", "LA": "Laos", "LB": "Liban", "LC": "Sainte-Lucie", "LI": "Liechtenstein", "LK": "Sri Lanka", "LR": "Liberia", "LS": "Lesotho", "LT": "Lituanie", "LU": "Luxembourg", "LV": "Lettonie", "LY": "Libye", "MA": "Maroc", "MC": "Monaco", "MD": "Moldavie", "ME": "Monténégro", "MF": "Saint-Martin", "MG": "Madagascar", "MH": "Îles Marshall", "MK": "Macédoine du Nord", "ML": "Mali", "MM": "Myanmar (Birmanie)", "MN": "Mongolie", "MO": "R.A.S. chinoise de Macao", "MP": "Îles Mariannes du Nord", "MQ": "Martinique", "MR": "Mauritanie", "MS": "Montserrat", "MT": "Malte", "MU": "Maurice", "MV": "Maldives", "MW": "Malawi", "MX": "Mexique", "MY": "Malaisie", "MZ": "Mozambique", "NA": "Namibie", "NC": "Nouvelle-Calédonie", "NE": "Niger", "NF": "Île Norfolk", "NG": "Nigeria", "NI": "Nicaragua", "NL": "Pays-Bas", "NO": "Norvège", "NP": "Népal", "NR": "Nauru", "NU": "Niue", "NZ": "Nouvelle-Zélande", "OM": "Oman", "PA": "Panama", "PE": "Pérou", "PF": "Polynésie française", "PG": "Papouasie-Nouvelle-Guinée", "PH": "Philippines", "PK": "Pakistan", "PL": "Pologne", "PM": "Saint-Pierre-et-Miquelon", "PN": "Îles Pitcairn", "PR": "Porto Rico", "PS": "Territoires palestiniens", "PT": "Portugal", "PW": "Palaos", "PY": "Paraguay", "QA": "Qatar", "QO": "régions éloignées de l'Océanie", "RE": "La Réunion", "RO": "Roumanie", "RS": "Serbie", "RU": "Russie", "RW": "Rwanda", "SA": "Arabie saoudite", "SB": "Îles Salomon", "SC": "Seychelles", "SD": "Soudan", "SE": "Suède", "SG": "Singapour", "SH": "Sainte-Hélène", "SI": "Slovénie", "SJ": "Svalbard et Jan Mayen", "SK": "Slovaquie", "SL": "Sierra Leone", "SM": "Saint-Marin", "SN": "Sénégal", "SO": "Somalie", "SR": "Suriname", "SS": "Soudan du Sud", "ST": "Sao Tomé-et-Principe", "SV": "Salvador", "SX": "Saint-Martin (partie néerlandaise)", "SY": "Syrie", "SZ": "Eswatini", "TA": "Tristan da Cunha", "TC": "Îles Turques-et-Caïques", "TD": "Tchad", "TF": "Terres australes françaises", "TG": "Togo", "TH": "Thaïlande", "TJ": "Tadjikistan", "TK": "Tokelau", "TL": "Timor oriental", "TM": "Turkménistan", "TN": "Tunisie", "TO": "Tonga", "TR": "Turquie", "TT": "Trinité-et-Tobago", "TV": "Tuvalu", "TW": "Taïwan", "TZ": "Tanzanie", "UA": "Ukraine", "UG": "Ouganda", "UM": "Îles mineures éloignées des États-Unis", "UN": "Nations Unies", "US": "États-Unis", "UY": "Uruguay", "UZ": "Ouzbékistan", "VA": "État de la Cité du Vatican", "VC": "Saint-Vincent-et-les Grenadines", "VE": "Venezuela", "VG": "Îles Vierges britanniques", "VI": "Îles Vierges des États-Unis", "VN": "Viêt Nam", "VU": "Vanuatu", "WF": "Wallis-et-Futuna", "WS": "Samoa", "XA": "pseudo-accents", "XB": "pseudo-bidi", "XK": "Kosovo", "YE": "Yémen", "YT": "Mayotte", "ZA": "Afrique du Sud", "ZM": "Zambie", "ZW": "Zimbabwe", "ZZ": "région indéterminée"}''')
LANG = json.loads(r'''{"Afar": "Afar", "Abkhazian": "Abkhaze", "Acehnese": "Aceh", "Acoli": "Acoli", "Adangme": "Adangme", "Adyghe": "Adyguéen", "Avestan": "Avestique", "Tunisian Arabic": "Arabe tunisien", "Afrikaans": "Afrikaans", "Afrihili": "Afrihili", "Aghem": "Aghem", "Ainu": "Aïnou", "Akan": "Akan", "Akkadian": "Akkadien", "Alabama": "Alabama", "Aleut": "Aléoute", "Gheg Albanian": "Guègue", "Southern Altai": "Altaï du sud", "Amharic": "Amharique", "Aragonese": "Aragonais", "Old English": "Ancien anglais", "Obolo": "Obolo", "Angika": "Angika", "Arabic": "Arabe", "Aramaic": "Araméen", "Mapuche": "Mapuche", "Araona": "Araona", "Arapaho": "Arapaho", "Algerian Arabic": "Arabe algérien", "Najdi Arabic": "Arabe najdi", "Arawak": "Arawak", "Moroccan Arabic": "Arabe marocain", "Egyptian Arabic": "Arabe égyptien", "Assamese": "Assamais", "Asu": "Asu", "American Sign Language": "Langue des signes américaine", "Asturian": "Asturien", "Atikamekw": "Atikamekw", "Avaric": "Avar", "Kotava": "Kotava", "Awadhi": "Awadhi", "Aymara": "Aymara", "Azerbaijani": "Azerbaïdjanais", "Bashkir": "Bachkir", "Baluchi": "Baloutchi", "Balinese": "Balinais", "Bavarian": "Bavarois", "Basaa": "Bassa", "Bamun": "Bamoun", "Batak Toba": "Batak toba", "Ghomala": "Ghomalaʼ", "Belarusian": "Biélorusse", "Beja": "Bedja", "Bemba": "Bemba", "Betawi": "Betawi", "Bena": "Bena", "Bafut": "Bafut", "Badaga": "Badaga", "Bulgarian": "Bulgare", "Haryanvi": "Haryanvi", "Western Balochi": "Baloutchi occidental", "Bhojpuri": "Bhodjpouri", "Bislama": "Bichelamar", "Bikol": "Bikol", "Bini": "Bini", "Banjar": "Banjar", "Kom": "Kom", "Siksiká": "Siksika", "Anii": "Anii", "Bambara": "Bambara", "Bangla": "Bengali", "Tibetan": "Tibétain", "Bishnupriya": "Bishnupriya", "Bakhtiari": "Bakhtiari", "Breton": "Breton", "Braj": "Braj", "Brahui": "Brahoui", "Bodo": "Bodo", "Bosnian": "Bosniaque", "Akoose": "Akoose", "Buriat": "Bouriate", "Buginese": "Bugi", "Bulu": "Boulou", "Blin": "Blin", "Medumba": "Médumba", "Catalan": "Catalan", "Caddo": "Caddo", "Carib": "Caribe", "Cayuga": "Cayuga", "Atsam": "Atsam", "Chakma": "Changma kodha", "Chechen": "Tchétchène", "Cebuano": "Cebuano", "Chiga": "Kiga", "Chamorro": "Chamorro", "Chibcha": "Chibcha", "Chagatai": "Tchaghataï", "Chuukese": "Chuuk", "Mari": "Mari", "Chinook Jargon": "Jargon chinook", "Choctaw": "Choctaw", "Chipewyan": "Chipewyan", "Cherokee": "Cherokee", "Cheyenne": "Cheyenne", "Central Kurdish": "Sorani", "Chilcotin": "Chilcotin", "Corsican": "Corse", "Coptic": "Copte", "Capiznon": "Capiznon", "Cree": "Cree", "Michif": "Mitchif", "Crimean Tatar": "Tatar de crimée", "Southern East Cree": "Cri de l'est (dialecte du sud)", "Plains Cree": "Cri des plaines", "Northern East Cree": "Cri de l'est (dialecte du nord)", "Moose Cree": "Cri de moose", "Carolina Algonquian": "Algonquin de caroline", "Seselwa Creole French": "Créole seychellois", "Czech": "Tchèque", "Kashubian": "Kachoube", "Swampy Cree": "Cri des marais", "Church Slavic": "Slavon d'église", "Chuvash": "Tchouvache", "Welsh": "Gallois", "Danish": "Danois", "Dakota": "Dakota", "Dargwa": "Dargwa", "Taita": "Taita", "German": "Allemand", "Delaware": "Delaware", "Slave": "Esclave", "Dogrib": "Dogrib", "Dinka": "Dinka", "Zarma": "Zarma", "Dogri": "Dogri", "Lower Sorbian": "Bas-sorabe", "Central Dusun": "Dusun central", "Duala": "Douala", "Middle Dutch": "Moyen néerlandais", "Divehi": "Maldivien", "Jola-Fonyi": "Diola-fogny", "Dyula": "Dioula", "Dzongkha": "Dzongkha", "Dazaga": "Dazaga", "Embu": "Embu", "Ewe": "Éwé", "Efik": "Éfik", "Emilian": "Émilien", "Ancient Egyptian": "Égyptien ancien", "Ekajuk": "Ékadjouk", "Greek": "Grec", "Elamite": "Élamite", "English": "Anglais", "Middle English": "Moyen anglais", "Esperanto": "Espéranto", "Spanish": "Espagnol", "Central Yupik": "Youpik central", "Estonian": "Estonien", "Basque": "Basque", "Ewondo": "Éwondo", "Extremaduran": "Estrémègne", "Persian": "Persan", "Fang": "Fang", "Fanti": "Fanti", "Fula": "Peul", "Finnish": "Finnois", "Filipino": "Filipino", "Tornedalen Finnish": "Finnois tornédalien", "Fijian": "Fidjien", "Faroese": "Féroïen", "Fon": "Fon", "French": "Français", "Cajun French": "Français cadien", "Middle French": "Moyen français", "Old French": "Ancien français", "Arpitan": "Francoprovençal", "Northern Frisian": "Frison septentrional", "Eastern Frisian": "Frison oriental", "Friulian": "Frioulan", "Western Frisian": "Frison occidental", "Irish": "Irlandais", "Ga": "Ga", "Gagauz": "Gagaouze", "Gan Chinese": "Gan", "Gayo": "Gayo", "Gbaya": "Gbaya", "Zoroastrian Dari": "Dari zoroastrien", "Scottish Gaelic": "Gaélique écossais", "Geez": "Guèze", "Gilbertese": "Gilbertin", "Galician": "Galicien", "Gilaki": "Gilaki", "Middle High German": "Moyen haut-allemand", "Guarani": "Guarani", "Old High German": "Ancien haut allemand", "Gondi": "Gondi", "Gorontalo": "Gorontalo", "Gothic": "Gotique", "Grebo": "Grebo", "Ancient Greek": "Grec ancien", "Swiss German": "Suisse allemand", "Gujarati": "Goudjarati", "Wayuu": "Wayuu", "Frafra": "Gurenne", "Gusii": "Gusii", "Manx": "Mannois", "Gwichʼin": "Gwichʼin", "Hausa": "Haoussa", "Haida": "Haïda", "Hakka Chinese": "Hakka", "Hawaiian": "Hawaïen", "Southern Haida": "Haïda du sud", "Hebrew": "Hébreu", "Hindi": "Hindi", "Fiji Hindi": "Hindi fidjien", "Hiligaynon": "Hiligaynon", "Hittite": "Hittite", "Hmong": "Hmong", "Hiri Motu": "Hiri motu", "Croatian": "Croate", "Upper Sorbian": "Haut-sorabe", "Xiang Chinese": "Xiang", "Haitian Creole": "Créole haïtien", "Hungarian": "Hongrois", "Hupa": "Hupa", "Halkomelem": "Halkomelem", "Armenian": "Arménien", "Herero": "Héréro", "Interlingua": "Interlingua", "Iban": "Iban", "Ibibio": "Ibibio", "Indonesian": "Indonésien", "Interlingue": "Interlingue", "Igbo": "Igbo", "Sichuan Yi": "Yi du sichuan", "Inupiaq": "Inupiaq", "Western Canadian Inuktitut": "Inuktitut de l'ouest canadien", "Iloko": "Ilocano", "Ingush": "Ingouche", "Ido": "Ido", "Icelandic": "Islandais", "Italian": "Italien", "Inuktitut": "Inuktitut", "Ingrian": "Ingrien", "Japanese": "Japonais", "Jamaican Creole English": "Créole jamaïcain", "Lojban": "Lojban", "Ngomba": "Ngomba", "Machame": "Matchamé", "Judeo-Persian": "Judéo-persan", "Judeo-Arabic": "Judéo-arabe", "Jutish": "Jute", "Javanese": "Javanais", "Georgian": "Géorgien", "Kara-Kalpak": "Karakalpak", "Kabyle": "Kabyle", "Kachin": "Kachin", "Jju": "Jju", "Kamba": "Kamba", "Kawi": "Kawi", "Kabardian": "Kabarde", "Kanembu": "Kanembou", "Tyap": "Tyap", "Makonde": "Makondé", "Kabuverdianu": "Capverdien", "Kenyang": "Kényang", "Koro": "Koro", "Kongo": "Kikongo", "Kaingang": "Caingangue", "Khasi": "Khasi", "Khotanese": "Khotanais", "Koyra Chiini": "Koyra chiini", "Khowar": "Khowar", "Kikuyu": "Kikuyu", "Kirmanjki": "Kirmanjki", "Kuanyama": "Kuanyama", "Kazakh": "Kazakh", "Kako": "Kako", "Kalaallisut": "Groenlandais", "Kalenjin": "Kalendjin", "Khmer": "Khmer", "Kimbundu": "Kimboundou", "Kannada": "Kannada", "Korean": "Coréen", "Komi-Permyak": "Komi-permiak", "Konkani": "Konkani", "Kosraean": "Kosraéen", "Kpelle": "Kpellé", "Kanuri": "Kanouri", "Karachay-Balkar": "Karatchaï balkar", "Krio": "Krio", "Kinaray-a": "Kinaray-a", "Karelian": "Carélien", "Kurukh": "Kouroukh", "Kashmiri": "Cachemiri", "Shambala": "Shambala", "Bafia": "Bafia", "Colognian": "Kölsch", "Kurdish": "Kurde", "Kumyk": "Koumyk", "Kutenai": "Kutenai", "Komi": "Komi", "Cornish": "Cornique", "Kwakʼwala": "Kwak'wala", "Kuvi": "Kuvi", "Kyrgyz": "Kirghize", "Latin": "Latin", "Ladino": "Ladino", "Langi": "Langi", "Western Panjabi": "Lahnda", "Lamba": "Lamba", "Luxembourgish": "Luxembourgeois", "Lezghian": "Lezghien", "Lingua Franca Nova": "Lingua franca nova", "Ganda": "Ganda", "Limburgish": "Limbourgeois", "Ligurian": "Ligure", "Lillooet": "Lillooet", "Livonian": "Livonien", "Lakota": "Lakota", "Lombard": "Lombard", "Lingala": "Lingala", "Lao": "Lao", "Mongo": "Mongo", "Louisiana Creole": "Créole louisianais", "Lozi": "Lozi", "Northern Luri": "Lori du nord", "Saamia": "Samia", "Lithuanian": "Lituanien", "Latgalian": "Latgalien", "Luba-Katanga": "Luba-katanga (kiluba)", "Luba-Lulua": "Luba-kasaï (ciluba)", "Luiseno": "Luiseño", "Lunda": "Lunda", "Mizo": "Lushaï", "Luyia": "Luyia", "Latvian": "Letton", "Literary Chinese": "Chinois littéraire", "Laz": "Laze", "Madurese": "Madurais", "Mafa": "Mafa", "Magahi": "Magahi", "Maithili": "Maïthili", "Makasar": "Makassar", "Mandingo": "Mandingue", "Masai": "Maasaï", "Maba": "Maba", "Moksha": "Mokcha", "Mandar": "Mandar", "Mende": "Mendé", "Meru": "Meru", "Morisyen": "Créole mauricien", "Malagasy": "Malgache", "Middle Irish": "Moyen irlandais", "Makhuwa-Meetto": "Makua", "Metaʼ": "Metaʼ", "Marshallese": "Marshallais", "Māori": "Maori", "Mi'kmaw": "Micmac", "Minangkabau": "Minangkabau", "Macedonian": "Macédonien", "Malayalam": "Malayalam", "Mongolian": "Mongol", "Manchu": "Mandchou", "Manipuri": "Manipuri", "Innu-aimun": "Innu-aimun", "Mohawk": "Mohawk", "Mossi": "Moré", "Marathi": "Marathi", "Western Mari": "Mari occidental", "Malay": "Malais", "Maltese": "Maltais", "Mundang": "Moundang", "Multiple languages": "Multilingue", "Muscogee": "Creek", "Mirandese": "Mirandais", "Marwari": "Marwarî", "Mentawai": "Mentawaï", "Burmese": "Birman", "Myene": "Myènè", "Erzya": "Erzya", "Mazanderani": "Mazandérani", "Nauru": "Nauruan", "Min Nan Chinese": "Minnan", "Neapolitan": "Napolitain", "Nama": "Nama", "Norwegian Bokmål": "Norvégien bokmål", "North Ndebele": "Ndébélé du nord", "Low German": "Bas-allemand", "Nepali": "Népalais", "Newari": "Newari", "Ndonga": "Ndonga", "Nias": "Niha", "Niuean": "Niuéen", "Ao Naga": "Ao", "Dutch": "Néerlandais", "Kwasio": "Ngoumba", "Norwegian Nynorsk": "Norvégien nynorsk", "Ngiemboon": "Ngiemboon", "Norwegian": "Norvégien", "Nogai": "Nogaï", "Old Norse": "Vieux norrois", "Novial": "Novial", "N’Ko": "N'ko", "South Ndebele": "Ndébélé du sud", "Northern Sotho": "Sotho du nord", "Nuer": "Nuer", "Navajo": "Navajo", "Classical Newari": "Newarî classique", "Nyanja": "Chewa", "Nyamwezi": "Nyamwezi", "Nyankole": "Nyankolé", "Nyoro": "Nyoro", "Nzima": "Nzema", "Occitan": "Occitan", "Ojibwa": "Ojibwa", "Northwestern Ojibwa": "Ojibwé du nord-ouest", "Central Ojibwa": "Ojibwé central", "Oji-Cree": "Oji-cri", "Western Ojibwa": "Ojibwé occidental", "Okanagan": "Colville-okanagan", "Oromo": "Oromo", "Odia": "Odia", "Ossetic": "Ossète", "Osage": "Osage", "Ottoman Turkish": "Turc ottoman", "Punjabi": "Pendjabi", "Pangasinan": "Pangasinan", "Pahlavi": "Pahlavi", "Pampanga": "Pampangan", "Papiamento": "Papiamento", "Palauan": "Palau", "Picard": "Picard", "Nigerian Pidgin": "Pidgin nigérian", "Pennsylvania German": "Pennsilfaanisch", "Plautdietsch": "Bas-prussien", "Old Persian": "Persan ancien", "Palatine German": "Allemand palatin", "Phoenician": "Phénicien", "Pali": "Pali", "Pijin": "Pijin", "Polish": "Polonais", "Piedmontese": "Piémontais", "Pontic": "Pontique", "Pohnpeian": "Pohnpei", "Maliseet-Passamaquoddy": "Malécite-passamaquoddy", "Prussian": "Prussien", "Old Provençal": "Provençal ancien", "Pashto": "Pachto", "Portuguese": "Portugais", "Quechua": "Quechua", "Kʼicheʼ": "Quiché", "Chimborazo Highland Quichua": "Quichua du haut-chimborazo", "Rajasthani": "Rajasthani", "Rapanui": "Rapanui", "Rarotongan": "Rarotongien", "Romagnol": "Romagnol", "Rohingya": "Rohingya", "Riffian": "Rifain", "Romansh": "Romanche", "Rundi": "Roundi", "Romanian": "Roumain", "Rombo": "Rombo", "Romany": "Romani", "Rotuman": "Rotuman", "Russian": "Russe", "Rusyn": "Ruthène", "Roviana": "Roviana", "Aromanian": "Aroumain", "Kinyarwanda": "Kinyarwanda", "Rwa": "Rwa", "Sanskrit": "Sanskrit", "Sandawe": "Sandawe", "Yakut": "Iakoute", "Samaritan Aramaic": "Araméen samaritain", "Samburu": "Samburu", "Sasak": "Sasak", "Santali": "Santali", "Saurashtra": "Saurashtra", "Ngambay": "Ngambay", "Sangu": "Isangu", "Sardinian": "Sarde", "Sicilian": "Sicilien", "Scots": "Écossais", "Sindhi": "Sindhi", "Sassarese Sardinian": "Sarde sassarais", "Southern Kurdish": "Kurde du sud", "Northern Sami": "Same du nord", "Seneca": "Seneca", "Sena": "Cisena", "Seri": "Séri", "Selkup": "Selkoupe", "Koyraboro Senni": "Koyraboro senni", "Sango": "Sango", "Old Irish": "Ancien irlandais", "Samogitian": "Samogitien", "Serbo-Croatian": "Serbo-croate", "Tachelhit": "Chleuh", "Shan": "Shan", "Chadian Arabic": "Arabe tchadien", "Sinhala": "Cingalais", "Sidamo": "Sidamo", "Slovak": "Slovaque", "Slovenian": "Slovène", "Southern Lushootseed": "Lushootseed du sud", "Lower Silesian": "Bas-silésien", "Selayar": "Sélayar", "Samoan": "Samoan", "Southern Sami": "Same du sud", "Lule Sami": "Same de lule", "Inari Sami": "Same d'inari", "Skolt Sami": "Same skolt", "Shona": "Shona", "Soninke": "Soninké", "Somali": "Somali", "Sogdien": "Sogdien", "Albanian": "Albanais", "Serbian": "Serbe", "Sranan Tongo": "Sranan tongo", "Serer": "Sérère", "Swati": "Swati", "Saho": "Saho", "Southern Sotho": "Sotho du sud", "Saterland Frisian": "Saterlandais", "Straits Salish": "Salish des détroits", "Sundanese": "Soundanais", "Sukuma": "Soukouma", "Susu": "Soussou", "Sumerian": "Sumérien", "Swedish": "Suédois", "Swahili": "Swahili", "Comorian": "Comorien", "Classical Syriac": "Syriaque classique", "Syriac": "Syriaque", "Silesian": "Silésien", "Tamil": "Tamoul", "Southern Tutchone": "Tutchone du sud", "Tulu": "Toulou", "Telugu": "Télougou", "Timne": "Timné", "Teso": "Teso", "Tereno": "Tereno", "Tetum": "Tétoum", "Tajik": "Tadjik", "Tagish": "Tagish", "Thai": "Thaï", "Tahltan": "Tahltan", "Tigrinya": "Tigrigna", "Tigre": "Tigré", "Tiv": "Tiv", "Turkmen": "Turkmène", "Tokelau": "Tokelau", "Tsakhur": "Tsakhour", "Tagalog": "Tagalog", "Klingon": "Klingon", "Tlingit": "Tlingit", "Talysh": "Talysh", "Tamashek": "Tamacheq", "Tswana": "Tswana", "Tongan": "Tongien", "Nyasa Tonga": "Tonga nyasa", "Toki Pona": "Toki pona", "Tok Pisin": "Tok pisin", "Turkish": "Turc", "Turoyo": "Touroyo", "Taroko": "Taroko", "Tsonga": "Tsonga", "Tsakonian": "Tsakonien", "Tsimshian": "Tsimshian", "Tatar": "Tatar", "Northern Tutchone": "Tutchone du nord", "Muslim Tat": "Tati caucasien", "Tumbuka": "Tumbuka", "Tuvalu": "Tuvalu", "Twi": "Twi", "Tasawaq": "Tasawaq", "Tahitian": "Tahitien", "Tuvinian": "Touvain", "Central Atlas Tamazight": "Amazighe de l'atlas central", "Udmurt": "Oudmourte", "Uyghur": "Ouïghour", "Ugaritic": "Ougaritique", "Ukrainian": "Ukrainien", "Umbundu": "Umbundu", "Unknown language": "Langue indéterminée", "Urdu": "Ourdou", "Uzbek": "Ouzbek", "Vai": "Vaï", "Venda": "Venda", "Venetian": "Vénitien", "Veps": "Vepse", "Vietnamese": "Vietnamien", "West Flemish": "Flamand occidental", "Main-Franconian": "Franconien du main", "Makhuwa": "Macua", "Volapük": "Volapük", "Votic": "Vote", "Võro": "Võro", "Vunjo": "Vunjo", "Walloon": "Wallon", "Walser": "Walser", "Wolaytta": "Walamo", "Waray": "Waray", "Washo": "Washo", "Warlpiri": "Warlpiri", "Wolof": "Wolof", "Wu Chinese": "Wu", "Kalmyk": "Kalmouk", "Xhosa": "Xhosa", "Mingrelian": "Mingrélien", "Kangri": "Kangri", "Soga": "Soga", "Yao": "Yao", "Yapese": "Yapois", "Yangben": "Yangben", "Yemba": "Yemba", "Yiddish": "Yiddish", "Yoruba": "Yoruba", "Nheengatu": "Nheengatou", "Cantonese": "Cantonais", "Zhuang": "Zhuang", "Zapotec": "Zapotèque", "Blissymbols": "Symboles bliss", "Zeelandic": "Zélandais", "Zenaga": "Zenaga", "Standard Moroccan Tamazight": "Amazighe standard marocain", "Chinese": "Chinois", "Zulu": "Zoulou", "Zuni": "Zuñi", "No linguistic content": "Sans contenu linguistique", "Zaza": "Zazaki"}''')
TITRES = json.loads(r'''{
 "/bac_guinee": "BAC Guinée : sujets et corrigés",
 "/bac": "BAC Sénégal : sujets et corrigés",
 "/hf/reussir-au-lycee": "Réussir au Lycée",
 "/bac_guinee_cpge": "BAC et CPGE Guinée : sujets et corrigés",
 "/": "Page d'accueil du site",
 "/hf/benin-bac-annales-sujets-corriges": "BAC Bénin : sujets et corrigés",
 "/hf/guinee-bac-cpge-annales-sujets-corriges": "BAC et CPGE Guinée (Hugging Face)",
 "/research": "Recherche",
 "/hf/edt-ul": "Emploi du temps 2026-2027, Université de Labé",
 "/hf/dakar-air-pathways-dust-fires": "Dakar : trajectoires de l'air, poussières et feux",
 "/hf/guinee-bac-annales-sujets-corrige": "BAC Guinée (ancienne adresse Hugging Face)",
 "/hf/serocovid-dakar-dashboard": "SéroCOVID Dakar",
 "/hf/senegal-guinee-paludisme-climat-alerte": "Sénégal et Guinée : paludisme, climat et alerte précoce",
 "/hf/africa-climate-risk-and-future-projections-atlas": "Atlas des risques climatiques et des projections futures de l'Afrique",
 "/hf/senegal-zones-inondables-exposition-3d": "Sénégal : zones inondables et exposition",
 "/hf/dashboard-drought-flood-heat-risk-drc": "RDC : sécheresse, inondation, chaleur",
 "/statistiques": "Statistiques de visites",
 "/publications": "Publications",
 "/contact": "Contact",
 "/about": "À propos",
 "/hf/dashboard-ews-malaria-senegal": "Alerte précoce du paludisme au Sénégal",
 "/hf/senegal-climat-mnt-colloque-2026": "Climat et MNT au Sénégal, 5e Colloque national sur les MNT",
 "/dashboards": "Outils et tableaux de bord",
 "/hf/ul-informatique-ia-l1": "Informatique et IA, Licence 1, Université de Labé",
 "/hf/senegal-bac-annales-officielles-entrainement": "BAC Sénégal (Hugging Face)"
}''')
TITRES.update({"/career": "Parcours", "/impact": "Impact", "/gallery": "Galerie", "/statistics": "Statistiques de visites (version anglaise)"})
CARTE = json.loads(r'''{"BI":["M492,338L492,338L491,340L491,340L491,340L491,340L491,341L491,341L491,341L491,342L491,342L492,342L492,342L493,342L493,342L494,343L494,343L494,343L494,344L494,345L493,345L492,345L492,345L492,345L492,346L492,346L491,347L491,347L491,348L490,348L490,349L489,350L489,350L488,352L486,353L486,353L484,353L484,352L483,350L482,349L482,349L482,347L482,346L482,345L482,345L482,344L482,343L482,342L481,342L481,341L481,341L481,341L481,340L481,340L482,340L482,340L483,340L483,341L484,341L484,341L485,341L486,341L486,341L487,341L487,340L487,339L487,338L488,338L489,338L489,338L489,338L489,338L490,338L490,338L491,338L491,338L492,338Z",487,345],"CM":["M335,287L336,287L336,286L337,285L337,284L338,282L338,281L338,280L339,279L339,278L340,277L341,276L342,276L342,276L343,275L343,275L344,274L344,273L344,273L345,273L346,272L347,271L347,272L347,272L347,272L348,272L349,272L349,272L349,272L350,271L350,271L350,271L351,271L352,272L353,273L353,273L353,274L353,275L354,275L354,275L355,275L355,275L356,275L356,274L357,274L357,274L357,272L357,272L358,272L358,271L359,271L359,270L359,270L358,269L359,269L359,268L360,267L360,267L360,266L361,265L362,263L362,262L362,261L363,260L364,260L365,259L365,259L366,258L366,258L366,257L366,256L366,255L367,254L367,253L368,253L368,253L369,252L369,251L369,250L369,250L369,250L370,249L370,247L371,245L372,243L373,242L374,241L375,241L375,241L376,241L377,240L378,239L378,239L378,239L378,238L378,237L378,237L379,235L379,234L379,234L378,234L378,234L378,233L377,233L376,233L376,233L376,232L375,232L375,231L375,231L375,227L376,227L377,228L378,228L378,229L379,230L380,231L380,232L380,233L381,234L381,235L382,236L382,236L382,237L382,238L382,239L382,240L382,241L381,242L382,244L382,245L383,246L383,247L384,248L385,249L386,250L385,250L384,250L383,250L382,250L382,250L380,250L378,250L377,250L376,250L375,250L375,251L374,252L374,253L375,253L375,254L376,255L377,256L378,257L379,258L380,258L380,258L380,258L381,259L382,260L383,262L384,264L384,265L385,266L385,266L385,266L385,267L385,267L385,268L384,269L383,269L383,270L383,270L382,271L382,272L382,273L381,273L380,275L380,276L380,276L379,277L379,277L378,277L378,277L378,278L377,278L377,278L377,279L378,279L378,279L378,279L378,279L379,279L379,282L378,283L378,283L378,283L378,284L378,284L378,284L379,284L379,285L379,288L379,288L380,289L381,289L381,290L382,291L382,292L382,292L382,293L382,293L382,293L382,293L382,293L382,294L383,295L384,296L385,297L385,298L386,298L387,299L387,299L388,299L388,299L388,300L388,300L389,301L389,301L389,302L389,302L389,302L389,303L389,303L389,304L389,304L390,305L390,305L390,306L389,306L389,306L389,307L389,308L389,308L389,309L389,309L389,309L389,309L388,309L388,308L387,308L386,307L384,307L384,307L383,307L383,307L382,307L382,307L382,307L381,307L381,307L381,307L380,306L380,306L379,306L379,306L379,306L378,306L378,306L376,306L374,306L373,306L371,306L369,306L369,305L369,305L368,305L366,305L365,305L364,305L364,305L363,305L361,305L361,305L360,305L357,305L355,305L355,305L355,305L355,306L354,306L351,306L349,306L348,306L346,306L345,305L345,305L345,305L345,305L344,305L344,303L345,302L345,300L345,299L345,298L345,298L343,296L344,295L343,296L343,295L343,294L343,294L343,294L344,294L344,294L343,293L343,293L344,292L343,292L343,293L343,293L342,292L342,292L342,293L342,293L342,293L341,293L341,293L341,293L340,293L339,292L339,292L338,291L338,291L338,290L338,290L338,289L338,289L338,289L337,289L337,289L337,288L336,288L336,289L336,289L336,289L335,289L335,288L336,287Z",365,281],"CF":["M446,259L447,259L447,260L447,261L447,262L447,262L448,262L449,262L451,263L451,263L452,264L454,266L454,266L454,267L454,267L454,268L454,268L455,269L456,270L459,271L460,272L460,272L461,273L462,273L462,274L462,275L462,276L462,276L462,277L463,277L463,278L464,278L465,279L465,279L466,280L467,280L468,280L468,281L468,281L468,282L468,282L468,284L469,284L469,285L467,284L467,284L467,284L466,285L465,285L465,285L464,285L461,284L458,284L457,284L456,283L455,284L454,285L454,285L453,286L452,286L451,286L448,286L448,286L447,286L445,287L444,287L443,287L442,288L441,288L440,288L440,288L439,288L438,287L437,288L436,288L436,289L435,290L435,291L434,292L434,292L434,292L430,291L429,291L428,291L426,291L426,290L426,291L425,290L424,290L422,290L421,290L421,289L420,289L420,288L418,287L417,286L416,285L415,285L415,285L413,285L412,285L410,286L409,289L408,290L407,290L407,291L407,292L407,293L407,295L407,296L407,296L406,296L406,295L405,296L404,296L404,296L404,296L403,296L403,296L403,296L402,296L402,296L402,296L401,296L399,295L399,295L399,295L398,296L397,296L396,296L394,296L393,296L393,296L392,297L392,297L392,298L392,299L392,299L392,300L392,301L392,301L391,302L391,303L390,304L390,305L389,304L389,304L389,303L389,303L389,302L389,302L389,302L389,301L389,301L388,300L388,300L388,299L388,299L387,299L387,299L386,298L385,298L385,297L384,296L383,295L382,294L382,293L382,293L382,293L382,293L382,293L382,292L382,292L382,291L381,290L381,289L380,289L379,288L379,288L379,285L379,284L378,284L378,284L378,284L378,283L378,283L378,283L379,282L379,279L378,279L378,279L378,279L378,279L377,279L377,278L377,278L378,278L378,277L378,277L379,277L379,277L380,276L380,276L380,275L381,273L382,273L382,272L382,271L383,270L383,270L383,269L384,269L385,268L385,268L386,268L387,268L388,268L389,267L390,267L391,266L391,266L392,265L392,265L392,265L392,265L393,266L393,267L394,267L394,267L395,267L396,266L396,266L397,266L398,265L399,265L399,265L400,264L401,264L402,264L404,264L406,264L407,264L407,264L407,263L407,263L408,262L409,261L410,260L410,260L410,260L410,260L410,259L410,259L409,258L409,258L409,258L409,258L409,257L410,257L411,257L413,257L414,257L414,257L416,257L417,256L417,256L419,256L421,255L421,255L422,255L422,254L422,254L423,253L424,252L424,252L426,250L426,250L427,250L427,249L428,248L428,248L428,248L429,248L429,247L429,246L429,246L429,246L429,245L429,245L431,244L431,244L431,244L432,244L432,244L432,244L433,243L434,243L435,243L436,243L436,243L437,243L437,243L438,244L438,244L440,246L440,247L441,249L442,250L443,251L443,252L443,253L443,255L442,255L441,256L441,257L442,257L442,257L442,257L442,258L442,259L443,259L445,259L446,259Z",420,274],"TD":["M445,180L445,183L445,187L445,190L445,193L445,197L445,200L445,203L445,207L445,208L445,208L445,208L445,208L443,208L442,208L441,208L440,208L439,208L438,209L438,209L438,211L438,212L438,212L437,213L437,213L437,213L436,214L436,214L436,215L436,215L436,216L435,216L434,216L434,216L434,217L434,217L434,217L434,218L434,219L435,219L435,219L435,220L435,220L434,220L433,220L433,221L433,221L432,221L432,222L432,222L432,223L432,223L433,224L433,225L433,225L433,226L433,226L432,226L431,227L430,228L430,229L430,230L430,230L430,230L431,230L431,230L432,230L433,230L434,230L434,231L434,232L434,233L434,234L434,235L435,235L435,235L435,235L435,238L435,238L436,239L436,239L436,239L437,240L437,240L438,240L438,241L438,241L437,242L437,243L437,243L436,243L436,243L435,243L434,243L433,243L432,244L432,244L432,244L431,244L431,244L431,244L429,245L429,245L429,246L429,246L429,246L429,247L429,248L428,248L428,248L428,248L427,249L427,250L426,250L426,250L424,252L424,252L423,253L422,254L422,254L422,255L421,255L421,255L419,256L417,256L417,256L416,257L414,257L414,257L413,257L411,257L410,257L409,257L409,258L409,258L409,258L409,258L410,259L410,259L410,260L410,260L410,260L410,260L409,261L408,262L407,263L407,263L407,264L407,264L406,264L404,264L402,264L401,264L400,264L399,265L399,265L398,265L397,266L396,266L396,266L395,267L394,267L394,267L393,267L393,266L392,265L392,265L392,265L392,265L391,266L391,266L390,267L389,267L388,268L387,268L386,268L385,268L385,268L385,267L385,267L385,266L385,266L385,266L384,265L384,264L383,262L382,260L381,259L380,258L380,258L380,258L379,258L378,257L377,256L376,255L375,254L375,253L374,253L374,252L375,251L375,250L376,250L377,250L378,250L380,250L382,250L382,250L383,250L384,250L385,250L386,250L385,249L384,248L383,247L383,246L382,245L382,244L381,242L382,241L382,240L382,239L382,238L382,237L382,236L382,236L381,235L381,234L380,233L380,232L380,231L379,230L378,229L378,228L377,228L376,227L375,227L374,226L373,224L371,223L371,220L370,218L371,217L372,216L373,214L375,210L377,208L380,205L383,201L385,199L385,196L385,192L386,189L386,185L386,182L386,180L387,177L387,176L388,174L388,173L388,173L386,171L385,171L385,169L386,169L383,165L383,165L383,164L383,164L383,161L382,158L381,153L384,152L386,151L388,150L391,151L394,153L397,155L401,156L404,158L408,160L411,162L414,164L418,166L421,167L425,169L428,171L432,173L435,175L438,176L442,178Z",407,210],"CG":["M354,349L354,348L355,347L355,347L356,346L357,346L358,347L358,348L358,347L359,348L359,347L359,347L359,347L359,346L359,346L359,346L359,345L360,345L359,345L358,344L358,344L358,343L358,343L358,343L358,342L358,342L358,342L357,342L357,341L357,341L357,340L357,340L357,338L357,338L357,338L358,338L358,338L359,338L360,338L360,338L360,338L363,338L363,337L363,337L363,336L363,336L363,336L363,335L363,335L363,335L364,334L364,334L365,335L366,335L366,336L366,337L367,338L368,338L370,338L370,338L371,337L372,337L372,336L373,337L373,337L373,338L373,338L373,339L373,339L374,339L375,339L375,338L376,338L376,338L375,337L375,337L376,337L376,336L376,335L376,335L377,335L377,335L377,333L377,333L377,333L377,332L377,331L377,330L377,329L377,328L377,327L378,326L378,325L377,325L377,325L376,324L375,324L375,323L375,323L373,323L373,323L373,322L373,321L373,320L374,319L374,319L374,318L375,318L375,317L376,317L376,317L376,317L377,316L377,316L377,315L377,315L377,315L377,314L377,313L376,313L376,312L375,311L375,311L373,311L372,311L371,312L370,312L369,312L369,312L368,312L369,312L369,312L369,311L368,310L368,310L368,309L369,308L369,306L369,306L371,306L373,306L374,306L376,306L378,306L378,306L379,306L379,306L379,306L380,306L380,306L381,307L381,307L381,307L382,307L382,307L382,307L383,307L383,307L384,307L384,307L386,307L387,308L388,308L388,309L389,309L389,309L389,309L389,309L389,308L389,308L389,307L389,306L389,306L390,306L390,305L390,305L390,304L391,303L391,302L392,301L392,301L392,300L392,299L392,299L392,298L392,297L392,297L393,296L393,296L394,296L396,296L397,296L398,296L399,295L399,295L399,295L401,296L402,296L402,296L402,296L403,296L403,296L403,296L404,296L404,296L404,296L405,296L406,295L406,296L407,296L407,296L407,298L407,299L406,300L405,302L404,304L403,307L403,309L403,310L403,311L402,313L402,315L402,317L402,320L401,322L401,323L401,325L399,327L397,328L396,329L395,329L395,330L394,330L394,331L393,333L392,334L391,335L390,336L390,337L390,337L390,339L390,343L390,344L389,346L388,348L387,349L387,350L386,350L385,350L385,351L384,351L383,352L382,353L381,355L380,356L379,356L379,356L378,356L378,356L377,356L377,356L377,356L377,355L377,355L377,354L377,353L377,353L377,353L377,352L377,352L376,352L376,352L375,353L375,353L374,353L374,353L373,353L373,353L373,353L372,353L372,353L372,354L372,354L372,355L372,355L371,355L370,355L370,356L370,356L369,355L369,355L368,354L368,354L368,354L368,354L368,354L367,354L367,354L366,353L366,353L366,353L365,353L365,353L364,354L363,354L363,354L362,355L362,355L361,355L361,356L361,356L360,357L360,357L360,357L359,356L359,355L359,355L358,355L358,354L358,353L356,351L355,351Z",383,327],"CD":["M493,380L492,380L490,380L488,380L486,381L484,381L482,381L481,382L480,382L480,383L480,383L480,384L479,385L479,385L479,386L478,386L477,387L477,387L477,387L478,389L478,390L478,391L478,392L478,393L478,395L478,396L478,397L478,398L478,398L477,399L477,401L477,402L476,403L476,404L477,404L477,405L477,406L478,406L478,407L479,408L480,408L481,409L481,410L482,410L483,410L484,410L484,410L484,410L484,409L484,409L484,409L485,409L486,409L486,408L486,408L486,409L486,410L486,412L486,413L486,414L486,416L486,417L486,417L486,418L486,418L485,417L485,417L485,417L485,416L485,416L484,416L484,417L483,417L482,417L482,417L481,417L480,417L480,416L480,415L479,414L479,414L479,413L478,413L478,413L477,413L477,412L477,411L477,411L476,411L475,410L474,410L473,409L472,409L471,409L471,409L470,409L470,408L470,407L468,406L468,404L468,404L467,404L467,404L467,405L466,406L466,406L466,407L466,407L465,407L465,407L464,407L463,407L462,407L460,406L460,406L459,406L458,406L457,405L456,405L456,405L455,405L455,404L455,404L454,403L454,402L455,402L454,401L454,401L454,402L453,402L452,402L451,402L450,402L450,402L449,403L449,403L448,403L448,403L448,402L448,402L448,401L448,400L447,400L446,400L446,400L446,399L445,399L445,399L445,399L445,400L445,400L444,400L443,400L442,400L441,400L441,400L439,400L439,401L437,401L436,400L435,400L435,401L434,401L433,401L433,401L433,401L433,401L433,400L432,399L433,399L433,398L433,398L433,397L433,396L433,396L433,395L432,393L432,392L431,391L430,390L430,389L430,387L430,385L430,383L430,381L430,379L429,377L430,375L430,374L430,373L430,373L429,373L428,373L425,373L423,373L421,373L421,373L421,372L421,372L421,371L421,371L420,371L418,371L417,371L416,371L414,371L413,372L413,373L413,374L413,375L413,375L412,376L412,376L412,378L411,378L409,378L409,378L407,378L407,378L406,378L405,378L404,378L403,379L403,379L402,379L401,379L400,379L400,379L399,379L398,377L397,376L397,374L396,374L396,374L395,373L395,372L395,372L395,371L394,370L394,368L393,367L393,366L394,366L393,365L393,365L393,364L393,364L392,364L391,363L391,363L389,363L386,363L384,363L382,363L380,363L379,363L377,363L376,363L375,363L374,363L373,363L372,363L370,363L370,363L369,363L368,363L368,363L367,363L366,363L366,363L365,364L364,364L363,364L363,364L362,363L362,363L361,362L362,362L363,362L363,362L364,362L364,360L364,358L363,358L363,357L363,357L364,357L364,357L364,357L365,356L366,355L367,355L367,354L368,354L368,354L368,354L368,354L368,354L369,355L369,355L370,356L370,356L370,355L371,355L372,355L372,355L372,354L372,354L372,353L372,353L373,353L373,353L373,353L374,353L374,353L375,353L375,353L376,352L376,352L377,352L377,352L377,353L377,353L377,353L377,354L377,355L377,355L377,356L377,356L377,356L378,356L378,356L379,356L379,356L380,356L381,355L382,353L383,352L384,351L385,351L385,350L386,350L387,350L387,349L388,348L389,346L390,344L390,343L390,339L390,337L390,337L390,336L391,335L392,334L393,333L394,331L394,330L395,330L395,329L396,329L397,328L399,327L401,325L401,323L401,322L402,320L402,317L402,315L402,313L403,311L403,310L403,309L403,307L404,304L405,302L406,300L407,299L407,298L407,296L407,295L407,293L407,292L407,291L407,290L408,290L409,289L410,286L412,285L413,285L415,285L415,285L416,285L417,286L418,287L420,288L420,289L421,289L421,290L422,290L424,290L425,290L426,291L426,290L426,291L428,291L429,291L430,291L434,292L434,292L434,292L435,291L435,290L436,289L436,288L437,288L438,287L439,288L440,288L440,288L441,288L442,288L443,287L444,287L445,287L447,286L448,286L448,286L451,286L452,286L453,286L454,285L454,285L455,284L456,283L457,284L458,284L461,284L464,285L465,285L465,285L466,285L467,284L467,284L467,284L469,285L470,285L470,286L471,287L472,287L472,288L472,288L473,289L473,289L474,289L474,289L474,290L475,290L475,290L476,290L476,291L477,290L477,290L478,290L479,289L480,289L481,290L482,290L482,290L484,289L484,288L485,288L486,289L486,289L487,290L487,291L488,292L489,293L491,294L492,294L492,294L492,295L492,295L492,295L493,295L493,295L493,295L494,296L494,296L494,296L494,297L494,297L494,297L494,298L493,299L493,300L494,300L494,300L494,300L494,301L494,301L493,302L493,303L493,304L494,304L495,304L495,304L495,305L496,305L496,305L496,305L496,305L497,306L497,306L497,306L497,307L496,308L495,309L491,312L491,312L490,313L490,313L489,314L488,315L488,315L487,316L487,316L487,318L487,318L487,319L486,320L486,320L486,321L486,322L486,322L485,324L485,325L485,326L485,327L485,328L485,328L485,329L485,331L485,331L485,331L484,332L484,332L483,332L483,333L482,333L482,334L482,334L482,335L482,336L482,337L482,337L481,338L480,338L480,338L480,339L480,339L480,340L480,340L481,341L481,341L481,341L481,342L482,342L482,343L482,344L482,345L482,345L482,346L482,347L482,349L482,349L483,350L484,352L484,353L484,353L483,354L483,356L483,356L483,357L484,358L484,359L484,360L485,360L485,361L485,362L485,362L484,364L484,364L484,365L485,366L485,367L486,368L487,369L488,370L489,371L489,371L489,371L490,373L491,374L491,374L491,376L492,377L493,378L493,379Z",443,342],"BJ":["M286,277L286,277L287,276L287,275L286,274L286,274L286,274L286,273L286,273L286,272L286,271L286,271L286,269L286,266L286,264L286,262L286,260L286,259L286,257L286,256L285,255L284,254L284,254L284,253L284,252L284,250L284,250L283,249L281,248L280,247L280,247L280,247L280,245L281,244L281,243L281,243L281,243L281,242L282,242L282,242L282,242L282,242L282,242L282,241L283,241L283,241L283,241L283,241L283,241L284,241L284,240L284,240L285,240L285,239L285,239L285,239L286,239L286,240L288,239L289,240L291,238L291,238L291,236L292,236L292,235L291,234L291,234L292,233L293,233L293,233L294,233L294,233L295,233L295,233L295,233L297,234L298,235L298,236L299,236L299,236L300,237L300,238L300,238L299,239L299,240L301,241L301,241L301,242L301,242L301,243L301,244L301,244L302,245L302,245L302,247L301,247L301,247L301,247L301,247L300,247L300,248L300,248L301,249L300,250L300,250L299,251L299,251L298,251L298,251L298,252L298,253L297,253L297,254L297,255L297,256L296,256L295,257L294,257L294,259L294,260L294,261L294,262L294,262L294,264L294,265L294,265L294,266L294,267L294,267L294,268L294,268L294,268L294,269L294,270L294,271L294,271L294,271L294,272L294,273L294,273L294,274L294,274L294,275L294,276L291,276L288,277Z",291,252],"GQ":["M337,294L337,295L338,295L338,295L338,295L337,297L337,298L337,298L336,298L335,298L335,298L335,298L335,297L335,297L335,297L336,296L336,296L336,295L336,295ZM355,306L355,307L355,309L355,310L355,312L355,313L355,314L354,314L352,314L350,314L348,314L347,314L346,314L346,314L345,314L345,314L345,314L344,314L344,314L344,314L344,314L343,314L343,314L343,314L343,314L342,313L342,313L341,313L342,312L342,311L343,310L343,310L343,310L344,309L344,308L344,307L344,305L345,305L345,305L345,305L345,305L346,306L348,306L349,306L351,306L354,306Z",348,309],"ET":["M525,282L525,282L525,281L524,281L524,280L523,280L523,278L523,277L522,276L522,274L521,274L521,273L520,273L520,272L518,271L518,271L517,270L517,269L517,269L516,268L516,268L514,267L514,266L513,266L512,266L511,266L510,265L509,265L509,265L509,265L510,264L510,262L511,261L511,261L512,261L513,261L514,261L515,261L516,261L517,261L517,260L517,260L517,259L517,259L517,257L517,255L517,254L517,254L517,253L517,252L518,251L518,250L518,249L519,248L519,248L518,246L519,245L519,244L520,244L520,243L521,244L521,244L522,244L522,244L523,244L523,244L523,243L523,241L523,241L524,240L524,238L524,237L524,237L525,236L526,234L527,233L528,231L528,231L529,230L529,230L531,230L531,230L531,230L532,229L532,229L532,227L532,226L533,225L533,225L533,224L533,223L534,222L534,221L534,219L534,219L535,218L536,218L537,219L538,219L538,219L538,218L539,218L539,217L540,217L540,218L541,220L542,220L542,220L542,218L543,217L544,216L544,214L544,215L545,215L545,216L546,216L546,216L546,216L548,217L548,218L548,218L551,217L552,216L552,216L552,216L553,216L553,217L553,217L554,217L555,217L556,217L556,217L557,217L557,217L558,217L559,217L560,217L561,218L562,218L563,219L564,220L565,220L566,221L567,223L569,224L571,226L572,227L572,228L573,229L574,229L574,230L575,230L575,231L576,232L575,233L574,234L573,236L573,236L572,237L572,238L572,238L572,240L572,241L572,243L572,243L573,243L574,243L574,243L575,243L577,242L577,242L578,242L579,242L579,242L579,243L580,243L580,243L579,243L579,244L579,244L578,245L578,245L578,246L578,246L579,247L579,248L579,248L580,249L580,250L581,250L582,251L582,251L583,253L583,254L584,254L584,255L585,255L586,256L587,257L588,257L590,258L592,259L594,259L596,260L599,261L601,261L604,262L606,263L608,264L609,264L611,264L613,264L616,264L614,266L612,268L610,270L609,271L606,273L605,275L603,277L601,279L599,281L598,282L596,285L594,286L594,286L592,286L590,286L588,286L587,286L587,286L586,286L585,287L584,287L583,287L581,288L580,289L580,290L580,290L579,290L579,291L576,291L575,291L573,292L573,293L572,293L571,293L570,293L569,293L568,293L568,293L567,293L567,293L566,292L565,291L564,291L563,292L561,292L559,293L558,294L558,295L557,296L556,297L555,297L554,296L553,296L552,296L550,296L549,296L548,296L546,295L545,295L544,295L543,294L542,293L540,292L539,291L537,290L537,290L536,290L535,290L533,290L531,290L531,289L530,289L530,288L530,288L529,287L529,286L529,285L529,285L529,284L529,284L529,283L527,283L526,283L526,283L526,283L526,283L525,283L525,282Z",556,259],"ER":["M534,219L534,217L534,215L534,214L534,212L534,212L535,211L535,208L536,207L536,206L536,206L537,204L537,203L537,201L537,201L538,200L538,200L538,198L538,198L538,198L539,198L539,198L540,198L541,198L541,198L541,196L542,196L542,196L542,196L543,195L543,195L543,195L544,195L544,195L544,195L545,195L546,195L546,194L546,194L546,194L547,194L547,194L547,194L547,193L547,193L548,193L548,193L548,192L549,192L549,191L551,195L552,198L553,201L554,205L554,207L555,208L556,209L556,210L556,210L557,212L558,212L558,212L558,212L558,211L558,210L558,210L559,210L559,211L559,212L560,212L560,213L561,214L562,214L563,214L564,214L565,215L567,216L570,219L571,221L575,224L576,225L576,226L577,226L578,228L579,229L580,229L580,229L581,229L581,230L580,230L580,231L579,231L579,231L579,232L578,233L578,233L577,232L576,232L576,232L576,232L575,231L575,230L574,230L574,229L573,229L572,228L572,227L571,226L569,224L567,223L566,221L565,220L564,220L563,219L562,218L561,218L560,217L559,217L558,217L557,217L557,217L556,217L556,217L555,217L554,217L553,217L553,217L553,216L552,216L552,216L552,216L551,217L548,218L548,218L548,217L546,216L546,216L546,216L545,216L545,215L544,215L544,214L544,216L543,217L542,218L542,220L542,220L541,220L540,218L540,217L539,217L539,218L538,218L538,219L538,219L537,219L536,218L535,218L534,219ZM560,208L560,209L561,209L561,208L561,208L562,209L562,209L561,209L560,209L560,209L559,209L559,208L559,209L559,208L560,208L559,208L559,208L559,208L559,207L559,207L559,207L559,207L560,207L560,207Z",551,211],"DJ":["M582,239L581,240L581,241L580,243L579,243L579,242L579,242L578,242L577,242L577,242L575,243L574,243L574,243L573,243L572,243L572,243L572,241L572,240L572,238L572,238L572,237L573,236L573,236L574,234L575,233L576,232L576,232L576,232L577,232L578,233L578,233L579,232L579,231L579,231L580,231L580,230L581,230L581,230L582,232L583,233L583,234L583,235L583,235L582,236L581,237L579,237L578,238L577,238L577,239L577,239L578,239L579,238L580,238L581,238L582,238Z",577,237],"GA":["M369,306L369,306L369,308L368,309L368,310L368,310L369,311L369,312L369,312L368,312L369,312L369,312L370,312L371,312L372,311L373,311L375,311L375,311L376,312L376,313L377,313L377,314L377,315L377,315L377,315L377,316L377,316L376,317L376,317L376,317L375,317L375,318L374,318L374,319L374,319L373,320L373,321L373,322L373,323L373,323L375,323L375,323L375,324L376,324L377,325L377,325L378,325L378,326L377,327L377,328L377,329L377,330L377,331L377,332L377,333L377,333L377,333L377,335L377,335L376,335L376,335L376,336L376,337L375,337L375,337L376,338L376,338L375,338L375,339L374,339L373,339L373,339L373,338L373,338L373,337L373,337L372,336L372,337L371,337L370,338L370,338L368,338L367,338L366,337L366,336L366,335L365,335L364,334L364,334L363,335L363,335L363,335L363,336L363,336L363,336L363,337L363,337L363,338L360,338L360,338L360,338L359,338L358,338L358,338L357,338L357,338L357,338L357,340L357,340L357,341L357,341L357,342L358,342L358,342L358,342L358,343L358,343L358,343L358,344L358,344L359,345L360,345L359,345L359,346L359,346L359,346L359,347L359,347L359,347L359,348L358,347L358,348L358,347L357,346L356,346L355,347L355,347L354,348L354,349L353,348L352,347L352,347L350,345L350,345L348,343L346,341L344,339L344,339L344,339L346,340L346,340L346,339L345,339L345,339L344,338L343,338L343,338L343,338L343,337L342,337L341,336L341,335L341,335L341,335L342,335L342,335L342,335L341,334L341,334L340,334L340,334L340,332L339,331L339,331L341,333L341,333L342,333L342,333L342,332L342,332L341,332L341,332L341,332L341,332L341,331L341,331L341,331L340,331L340,331L339,330L338,329L338,329L338,328L338,328L337,325L337,326L337,326L338,326L339,326L339,326L339,326L340,325L341,324L341,322L341,320L341,319L341,319L341,319L341,319L342,320L342,320L343,320L344,321L344,321L344,320L346,320L345,320L344,320L343,319L342,319L341,318L341,317L341,317L342,317L342,317L343,317L343,317L343,317L343,317L343,316L343,314L343,314L343,314L343,314L344,314L344,314L344,314L344,314L345,314L345,314L345,314L346,314L346,314L347,314L348,314L350,314L352,314L354,314L355,314L355,313L355,312L355,310L355,309L355,307L355,306L355,305L355,305L355,305L357,305L360,305L361,305L361,305L363,305L364,305L364,305L365,305L366,305L368,305L369,305L369,305Z",358,325],"GM":["M157,224L159,224L161,224L163,224L164,224L165,223L166,222L167,222L168,222L168,222L170,223L170,223L171,224L172,224L172,224L173,224L173,224L174,224L174,224L175,224L176,225L176,225L176,226L175,226L173,226L172,226L170,225L169,225L169,225L168,225L168,224L167,224L167,224L167,224L167,224L166,225L166,225L165,225L163,225L163,226L162,226L162,227L161,227L159,227L158,227L156,227L156,227L155,228L155,227L155,226L156,225L156,225L157,225L157,225L157,226L158,226L159,226L160,226L160,226L160,225L161,225L162,225L164,225L165,225L165,225L165,224L164,224L162,225L160,225L158,226L158,225L157,225Z",165,225],"GH":["M274,242L275,242L275,242L275,243L274,244L274,245L274,245L274,245L275,246L275,246L276,246L276,247L277,248L277,248L277,248L277,248L277,250L277,251L277,251L277,252L277,252L277,252L277,252L277,252L277,253L277,253L277,253L277,253L276,253L277,253L276,254L276,254L277,254L277,254L277,253L278,253L278,254L278,254L278,254L278,255L278,256L278,257L278,258L278,258L278,258L277,259L277,259L278,259L278,260L279,261L280,262L280,262L279,262L279,263L279,263L279,266L278,267L278,268L278,268L278,268L279,269L279,269L279,270L279,271L279,271L279,271L278,271L278,272L278,272L278,272L279,273L279,273L279,274L280,274L280,275L280,275L280,275L281,276L281,276L282,276L282,277L282,277L282,277L283,277L283,277L283,278L283,278L282,279L282,279L281,280L280,280L279,280L277,280L274,282L272,282L271,283L270,283L269,284L267,284L264,285L263,286L262,286L260,287L260,287L259,287L258,286L255,286L254,285L253,285L253,285L253,285L253,285L254,285L254,285L255,285L255,284L255,284L255,283L255,283L255,283L255,281L255,281L254,281L254,281L253,281L253,280L253,279L253,278L252,276L252,275L252,275L252,274L252,274L252,273L252,273L252,272L253,271L253,270L253,270L253,269L254,268L254,266L254,266L255,265L255,265L255,265L256,264L256,264L256,264L256,263L256,263L256,263L257,263L257,263L256,261L256,259L256,258L256,258L256,257L256,257L255,257L255,256L256,255L256,255L255,255L255,254L256,254L255,254L255,253L255,252L255,252L255,251L255,250L255,249L255,248L255,248L255,248L255,247L255,247L255,247L255,247L254,246L254,246L254,246L254,245L254,243L255,243L255,243L255,243L257,243L259,243L261,243L263,243L263,242L264,242L266,243L267,242L268,243L268,243L269,243L270,243L270,243L270,243L270,243L271,243L271,242L271,242L272,242L272,242L272,242L272,242L273,241Z",266,264],"GN":["M202,261L201,261L201,261L200,262L200,262L199,262L199,262L199,262L199,262L199,262L199,261L199,260L200,259L200,259L200,259L199,258L199,257L199,257L198,256L198,256L198,256L198,256L199,255L199,255L199,255L198,254L197,253L197,252L196,251L196,251L195,250L195,250L195,250L193,250L191,250L190,250L190,250L188,251L187,250L186,251L186,251L186,251L185,252L185,252L185,252L185,253L185,253L184,253L184,254L183,255L183,255L182,256L182,256L182,256L181,257L181,257L181,256L180,257L180,256L180,256L180,255L179,255L179,254L179,254L178,253L177,253L178,252L178,251L177,251L177,250L177,250L177,251L176,251L175,250L175,249L175,249L175,249L175,249L174,249L172,248L171,246L171,245L171,244L171,244L170,245L170,244L170,244L170,243L169,243L169,243L169,243L168,244L168,244L168,244L168,243L168,243L168,242L170,240L170,239L170,239L171,239L172,239L173,238L173,238L174,238L175,238L177,237L177,236L177,236L177,235L176,235L176,235L176,234L175,234L175,234L176,234L176,233L177,233L177,233L177,233L177,232L177,232L177,231L177,230L179,230L180,231L181,231L181,231L182,231L182,231L182,231L182,231L182,232L182,232L182,232L183,232L183,231L183,232L184,232L184,232L185,232L186,233L186,233L186,233L187,233L188,233L189,232L190,232L191,232L192,232L193,232L194,232L193,233L193,233L193,234L193,234L193,234L194,235L194,235L195,235L195,235L196,235L196,234L196,234L197,234L197,234L198,235L198,236L198,236L199,236L199,236L199,236L199,236L199,235L200,234L201,234L201,234L202,234L202,234L203,234L205,235L205,235L206,235L206,234L206,234L207,234L208,233L208,233L208,233L208,233L208,233L208,232L208,232L208,232L209,232L209,232L210,232L210,232L211,233L211,234L211,234L212,236L212,237L212,238L212,238L213,238L213,238L213,239L213,239L214,239L214,240L215,240L215,240L215,240L215,240L214,241L214,241L214,241L213,242L213,242L213,243L213,243L214,243L214,242L215,242L215,243L216,243L216,243L215,244L215,244L216,245L216,246L216,247L218,247L218,248L218,248L218,249L218,249L217,249L217,250L217,250L217,251L217,252L217,253L217,254L218,254L218,254L219,254L218,255L218,256L219,256L219,256L219,256L218,257L218,257L218,258L218,259L219,259L220,260L220,260L220,261L220,261L220,261L219,261L219,261L219,261L218,261L217,261L217,261L216,261L216,261L216,261L216,262L216,263L217,263L217,263L217,263L218,263L218,264L218,264L217,264L217,265L217,265L217,266L216,267L216,267L215,267L215,267L214,267L214,267L214,267L214,266L213,266L213,266L213,267L213,267L213,267L213,268L212,268L212,269L212,269L211,269L211,269L211,269L211,269L210,270L210,270L210,270L209,269L209,269L209,269L208,268L208,269L208,268L207,268L207,268L208,268L208,267L208,267L208,266L208,266L208,265L208,265L208,264L207,264L207,264L207,263L207,263L207,263L207,262L207,262L207,261L206,261L206,261L206,261L206,261L206,261L206,261L205,261L205,260L205,260L205,260L203,261L203,261L203,261L203,260L202,261Z",197,247],"CI":["M218,249L218,249L219,248L219,248L220,247L220,247L221,247L221,247L221,247L222,247L222,247L222,247L222,248L224,248L224,248L225,249L225,249L225,249L225,249L225,248L225,248L225,248L225,247L226,247L226,247L227,247L227,247L227,247L227,246L227,246L227,245L227,245L228,246L229,246L229,246L229,246L229,245L229,245L229,245L229,245L230,245L230,245L230,245L230,246L230,246L231,247L231,247L230,247L230,248L230,248L231,248L231,248L232,248L232,248L232,248L233,248L233,247L233,247L234,247L235,247L235,247L236,247L236,248L237,247L238,248L238,248L239,249L239,249L239,250L240,251L240,251L241,252L242,252L242,252L243,252L243,252L244,252L244,252L245,251L246,251L247,251L248,250L249,250L251,250L251,251L252,251L252,251L253,252L253,252L253,252L254,253L254,253L254,253L255,254L255,254L255,254L255,254L256,254L255,254L255,255L256,255L256,255L255,256L255,257L256,257L256,257L256,258L256,258L256,259L256,261L257,263L257,263L256,263L256,263L256,263L256,264L256,264L256,264L255,265L255,265L255,265L254,266L254,266L254,268L253,269L253,270L253,270L253,271L252,272L252,273L252,273L252,274L252,274L252,275L252,275L252,276L253,278L253,279L253,280L253,281L254,281L254,281L255,281L255,281L255,283L255,283L255,283L255,284L255,284L255,285L254,285L254,285L253,285L253,285L253,285L252,284L252,283L252,283L252,283L251,285L251,285L247,284L246,284L245,283L244,283L242,284L242,284L245,284L246,284L246,284L242,284L240,285L239,285L239,284L237,284L237,284L237,285L237,285L238,284L239,285L235,285L233,286L232,286L228,287L226,288L225,288L224,289L223,289L222,290L221,290L221,290L221,289L221,287L221,286L221,286L221,285L221,285L221,285L221,284L222,283L222,282L222,282L222,282L222,281L222,280L222,280L221,280L221,280L220,279L220,279L219,279L219,278L219,278L219,277L219,277L218,276L217,276L217,276L216,276L216,276L215,276L215,276L215,275L214,275L214,275L214,275L213,275L215,273L215,273L215,272L215,272L216,271L216,271L215,268L215,268L214,267L214,267L215,267L215,267L216,267L216,267L217,266L217,265L217,265L217,264L218,264L218,264L218,263L217,263L217,263L217,263L216,263L216,262L216,261L216,261L216,261L217,261L217,261L218,261L219,261L219,261L219,261L220,261L220,261L220,261L220,260L220,260L219,259L218,259L218,258L218,257L218,257L219,256L219,256L219,256L218,256L218,255L219,254L218,254L218,254L217,254L217,253L217,252L217,251L217,250L217,250L217,249L218,249Z",235,267],"KE":["M566,337L566,337L566,336L567,336L567,336L567,336L567,336L567,336ZM516,328L516,327L516,324L516,321L516,320L517,319L517,319L517,318L518,317L518,316L518,316L519,315L520,314L520,313L521,313L521,313L522,313L522,312L522,312L522,312L522,311L522,311L522,311L523,310L523,310L523,310L523,309L523,309L523,308L523,307L523,305L523,304L523,304L523,303L522,303L522,303L522,302L522,301L522,301L521,300L520,299L520,299L519,297L519,297L520,296L519,295L519,295L518,295L518,294L518,294L518,294L517,294L516,291L518,290L519,288L521,287L523,285L524,283L525,282L525,282L525,283L526,283L526,283L526,283L526,283L527,283L529,283L529,284L529,284L529,285L529,285L529,286L529,287L530,288L530,288L530,289L531,289L531,290L533,290L535,290L536,290L537,290L537,290L539,291L540,292L542,293L543,294L544,295L545,295L546,295L548,296L549,296L550,296L552,296L553,296L554,296L555,297L556,297L557,296L558,295L558,294L559,293L561,292L563,292L564,291L565,291L566,292L567,293L567,293L568,293L568,293L569,293L570,293L571,293L572,293L572,294L571,296L569,298L567,300L566,301L566,301L566,302L566,305L566,311L566,317L566,323L566,326L566,327L567,329L568,330L569,332L570,332L570,333L570,333L569,335L568,335L567,335L567,335L566,335L566,335L566,336L566,336L565,336L565,336L566,337L565,337L565,338L565,338L564,339L562,339L561,340L561,340L560,341L560,343L560,344L560,344L559,345L559,346L558,346L558,347L558,348L557,349L557,349L557,350L557,350L557,351L556,351L555,353L555,354L554,354L554,354L553,355L553,355L553,354L552,353L551,353L549,352L548,351L547,350L546,349L545,349L544,348L543,347L543,347L543,347L543,346L542,346L542,346L542,346L542,346L542,345L543,345L543,344L543,344L542,343L542,343L542,342L540,342L539,341L537,340L535,339L534,338L532,337L531,337L529,336L528,335L526,334L525,333L523,332L522,331L520,331L519,330L517,329L517,329L516,328Z",543,317],"LS":["M479,546L478,546L478,546L478,546L477,546L477,546L477,546L476,547L475,548L475,549L475,549L474,550L474,550L474,550L473,550L472,550L471,549L471,549L471,548L470,548L470,548L470,548L470,548L469,548L469,547L469,547L469,546L469,546L468,545L468,545L468,544L467,543L467,542L467,542L467,542L468,541L469,541L469,541L470,540L470,539L470,539L470,539L471,538L471,537L472,536L473,536L473,536L474,535L475,534L477,534L478,534L478,533L478,534L479,534L479,534L480,535L480,535L480,536L481,536L482,537L483,537L483,538L483,538L483,539L484,539L484,539L483,540L483,541L483,542L482,542L482,543L482,543L482,544L481,545L481,545L480,545Z",475,542],"LR":["M193,272L193,272L194,271L195,270L195,269L196,268L196,268L197,267L199,266L199,266L199,265L199,264L200,263L201,263L201,263L201,262L202,261L202,261L202,261L203,260L203,261L203,261L203,261L205,260L205,260L205,260L205,261L206,261L206,261L206,261L206,261L206,261L206,261L207,261L207,262L207,262L207,263L207,263L207,263L207,264L207,264L208,264L208,265L208,265L208,266L208,266L208,267L208,267L208,268L207,268L207,268L208,268L208,269L208,268L209,269L209,269L209,269L210,270L210,270L210,270L211,269L211,269L211,269L211,269L212,269L212,269L212,268L213,268L213,267L213,267L213,267L213,266L213,266L214,266L214,267L214,267L214,267L214,267L215,268L215,268L216,271L216,271L215,272L215,272L215,273L215,273L213,275L214,275L214,275L214,275L215,275L215,276L215,276L216,276L216,276L217,276L217,276L218,276L219,277L219,277L219,278L219,278L219,279L220,279L220,279L221,280L221,280L222,280L222,280L222,281L222,282L222,282L222,282L222,283L221,284L221,285L221,285L221,285L221,286L221,286L221,287L221,289L221,290L221,290L220,290L218,289L216,289L210,285L208,284L206,282L202,278L201,277L199,277L199,277L198,276L198,275L196,275L194,274Z",208,275],"LY":["M342,96L343,95L344,95L345,94L345,94L346,93L347,92L347,91L348,90L348,90L347,89L347,87L347,85L347,85L347,84L348,84L348,83L349,83L350,83L350,82L350,81L351,81L351,81L352,80L353,79L354,79L355,78L356,77L357,77L357,76L356,75L356,74L356,73L356,73L356,71L356,71L358,71L359,72L362,74L363,74L365,74L368,73L369,73L371,74L372,74L373,74L375,75L376,75L377,76L378,77L383,78L383,78L384,80L384,81L384,82L385,84L386,85L386,86L387,86L389,87L392,87L394,87L398,89L401,90L402,90L404,91L407,94L409,95L411,95L412,95L414,94L415,93L417,91L418,90L418,89L418,88L418,87L417,86L417,85L416,82L417,81L417,80L418,79L419,77L421,76L424,74L426,74L427,74L428,73L429,73L430,73L432,73L433,73L435,74L436,75L438,75L439,76L439,77L439,78L439,78L440,79L444,80L445,80L446,81L446,81L449,81L450,81L452,81L452,81L453,82L453,83L453,84L453,84L453,85L453,85L452,86L451,86L451,88L452,89L452,90L452,91L452,92L452,93L452,94L450,95L450,96L450,96L451,98L451,99L451,101L452,103L452,104L452,104L452,106L452,108L452,110L452,111L452,113L452,115L452,117L452,119L452,120L452,122L452,124L452,126L452,128L452,129L452,131L452,133L452,135L452,136L452,138L452,140L452,142L452,144L452,145L452,147L452,149L452,150L452,152L452,154L452,156L452,157L452,159L452,161L452,165L452,168L452,172L452,176L452,176L452,176L452,176L452,176L450,176L449,176L447,176L445,176L445,177L445,178L445,179L445,180L442,178L438,176L435,175L432,173L428,171L425,169L421,167L418,166L414,164L411,162L408,160L404,158L401,156L397,155L394,153L391,151L388,150L386,151L384,152L381,153L378,155L376,156L376,156L376,156L373,154L371,152L370,152L367,151L363,150L360,149L359,148L358,146L357,144L357,143L356,143L354,142L351,141L349,142L349,142L348,141L348,141L347,140L347,139L346,137L346,136L346,135L344,133L343,131L342,129L342,129L342,128L342,127L344,126L345,125L345,125L345,123L345,122L344,121L344,120L344,119L345,117L345,115L345,113L344,109L345,106L344,105L344,104L344,103L343,101L343,100L343,99L341,98L341,97L342,96Z",402,121],"MG":["M627,410L627,411L628,412L629,414L629,414L630,415L630,416L631,419L631,422L632,426L632,427L632,429L633,430L634,432L633,434L632,435L632,436L632,436L631,436L631,436L630,435L630,433L629,432L629,432L628,432L628,433L628,433L628,434L628,435L628,436L628,437L628,437L629,438L629,438L629,440L629,441L628,442L628,442L628,443L628,443L628,443L627,443L627,444L626,446L626,446L627,449L626,451L626,454L625,455L624,457L623,460L622,463L622,466L621,468L620,470L619,473L618,477L617,480L615,485L615,485L615,487L615,489L614,491L613,494L613,495L613,496L612,498L611,499L611,500L611,501L611,501L610,503L609,505L608,505L607,506L606,506L604,506L603,507L601,508L600,509L599,509L598,509L596,509L595,509L593,508L592,507L591,507L590,507L590,507L589,506L588,505L588,505L588,504L587,504L587,503L587,502L586,501L585,500L585,499L585,498L585,497L585,495L585,494L585,493L585,493L585,492L585,491L584,490L583,488L583,488L583,487L582,485L582,484L582,482L582,481L583,480L583,480L583,480L583,479L583,479L584,477L585,476L585,476L586,475L586,475L587,473L588,471L588,471L589,469L590,468L590,467L590,466L591,464L591,463L591,462L590,461L589,459L589,459L589,458L589,457L589,456L588,455L588,454L588,451L588,450L587,449L587,448L587,447L590,442L591,441L590,440L591,439L591,438L591,438L591,438L594,438L594,438L595,437L596,436L596,436L597,436L597,437L597,437L598,436L598,436L599,436L599,436L599,436L599,435L600,435L601,435L602,435L603,435L603,435L604,436L604,436L605,436L605,436L604,435L604,435L604,434L604,434L605,433L606,432L608,431L608,431L609,431L609,432L609,432L609,432L609,432L610,432L610,431L610,431L609,431L609,430L610,429L611,429L611,428L611,427L612,427L612,427L612,427L612,428L612,428L612,429L612,429L612,429L613,429L613,428L614,427L614,427L614,426L615,427L616,427L615,426L614,424L616,422L616,422L616,422L616,421L615,421L615,420L615,420L615,419L616,419L616,419L617,419L617,420L618,420L618,419L619,418L619,418L620,418L622,416L622,414L622,413L622,412L622,412L621,411L622,410L622,411L623,410L623,409L624,408L625,408L625,408L625,409L626,409L626,410ZM618,417L618,417L617,417L617,416L618,416L618,416L618,416L618,417Z",607,462],"MW":["M521,408L521,408L521,408L521,408L521,407L521,407L522,407L522,407L522,408L522,408ZM521,407L521,408L521,408L520,407L520,407L521,407L521,407ZM511,422L510,421L510,421L510,422L509,422L509,422L509,422L509,422L509,421L508,420L508,420L508,420L508,420L508,420L508,419L508,419L507,419L507,419L508,418L508,418L508,418L509,417L509,416L509,416L509,416L509,415L509,414L509,414L509,413L509,413L509,412L509,412L511,411L512,411L512,411L513,410L513,410L513,410L512,410L512,409L511,408L511,406L511,406L511,405L511,404L511,404L511,404L511,403L511,403L512,402L512,401L512,401L511,400L511,399L511,399L511,399L512,399L512,398L513,398L514,397L514,397L514,396L513,396L513,395L513,394L513,394L512,394L511,393L512,392L512,392L511,391L511,391L511,390L511,390L510,390L510,390L510,390L510,390L509,390L509,390L509,389L509,389L509,389L509,388L509,388L509,388L510,389L511,389L512,389L512,390L513,390L513,390L514,390L515,390L515,390L516,390L516,390L516,390L516,390L516,390L516,389L516,389L517,389L519,391L519,391L520,392L520,393L520,393L520,394L521,395L520,395L520,396L521,396L521,396L521,397L521,398L521,398L521,399L521,400L521,400L521,401L521,401L521,401L522,402L522,402L522,402L522,402L522,402L523,403L523,403L523,404L523,404L522,404L521,404L521,404L521,405L520,406L520,406L520,407L519,408L519,408L519,409L519,410L520,411L520,412L520,414L520,415L520,416L520,417L521,418L521,418L522,418L523,418L524,419L525,421L526,422L527,423L528,425L530,427L530,428L530,428L529,429L529,431L529,432L529,434L529,436L529,437L529,437L528,437L526,438L526,438L526,438L525,439L525,440L525,441L525,441L525,441L525,442L526,445L525,445L525,445L524,445L524,445L524,444L524,444L524,444L524,443L524,443L524,443L523,442L522,441L521,440L520,439L520,439L519,438L519,438L519,437L519,437L519,437L518,436L518,436L518,435L518,435L519,434L519,433L519,433L520,431L520,430L520,429L520,429L520,427L520,426L519,425L519,425L518,425L517,425L517,425L516,425L515,426L514,426L514,426L514,426L513,425L512,424L511,422Z",518,416],"ML":["M194,232L194,232L193,231L193,231L193,231L194,230L193,229L194,228L193,228L193,228L193,227L193,227L192,226L192,226L192,225L192,225L191,225L191,225L191,226L191,226L190,225L190,225L190,225L190,224L189,223L189,223L189,222L190,222L190,222L189,221L189,221L189,220L189,219L189,219L189,218L188,218L188,217L188,217L188,216L187,215L189,215L189,215L189,215L190,214L190,213L190,212L191,212L191,211L191,210L192,210L192,209L193,209L193,209L194,209L195,211L196,212L197,212L197,212L198,211L198,210L199,210L199,210L200,210L201,210L202,210L202,210L203,211L204,211L205,210L207,210L207,210L208,210L207,209L208,209L208,208L208,208L208,209L209,210L209,210L211,210L212,210L214,210L215,210L217,210L218,210L219,210L221,210L222,210L224,210L225,210L227,210L228,210L230,210L231,210L233,210L234,210L235,210L236,208L236,206L237,204L235,203L235,202L234,200L234,198L234,196L234,194L234,193L233,191L233,189L233,187L233,185L233,183L232,181L232,180L232,178L232,176L232,174L231,172L231,170L231,168L231,166L231,164L230,163L230,161L230,159L230,157L230,155L229,153L229,151L229,149L229,147L229,145L228,143L228,141L228,139L228,138L230,138L232,138L235,138L238,138L240,138L243,139L245,141L247,142L249,144L252,146L254,147L256,149L258,151L261,152L263,154L265,155L268,157L270,159L272,160L275,162L277,164L279,165L282,167L283,168L283,168L283,169L283,169L283,170L283,170L284,171L286,172L286,172L286,173L287,173L287,174L288,174L288,174L290,174L291,174L292,176L292,176L294,176L295,176L295,176L296,177L297,177L297,178L297,178L297,178L297,179L298,180L298,181L298,181L298,181L297,181L297,182L297,182L297,182L297,183L297,183L298,184L298,184L299,184L299,184L299,184L301,183L302,183L305,183L305,184L305,186L305,188L305,190L305,192L305,194L305,196L305,199L305,199L304,200L304,202L304,203L303,205L303,206L303,206L302,207L302,207L302,208L302,208L302,208L301,209L300,210L300,211L298,210L296,210L296,210L296,210L296,211L294,211L292,211L290,211L288,211L286,211L284,211L283,212L281,213L281,213L280,214L278,214L277,213L276,214L276,214L275,213L273,213L272,213L272,213L271,213L271,213L270,213L269,213L268,214L267,215L267,215L266,215L264,216L263,217L263,217L262,217L261,217L261,217L260,219L260,219L257,219L257,219L256,219L255,220L254,221L254,222L254,223L254,223L254,223L253,223L253,223L252,223L252,223L251,224L251,225L251,226L251,226L250,227L250,227L249,227L247,225L247,225L246,225L245,226L245,226L244,227L244,227L244,228L244,228L245,229L245,230L243,230L243,231L243,231L243,232L243,233L243,233L242,234L242,234L242,234L241,235L241,235L239,235L238,236L238,236L237,236L237,237L237,237L237,238L237,238L237,238L237,239L237,240L237,241L237,242L236,242L236,242L236,243L236,244L236,245L236,246L236,246L235,247L235,247L234,247L233,247L233,247L233,248L232,248L232,248L232,248L231,248L231,248L230,248L230,248L230,247L231,247L231,247L230,246L230,246L230,245L230,245L230,245L229,245L229,245L229,245L229,245L229,246L229,246L229,246L228,246L227,245L227,245L227,246L227,246L227,247L227,247L227,247L226,247L226,247L225,247L225,248L225,248L225,248L225,249L225,249L225,249L225,249L224,248L224,248L222,248L222,247L222,247L222,247L221,247L221,247L221,247L220,247L220,247L219,248L219,248L218,249L218,249L218,248L218,248L218,247L216,247L216,246L216,245L215,244L215,244L216,243L216,243L215,243L215,242L214,242L214,243L213,243L213,243L213,242L213,242L214,241L214,241L214,241L215,240L215,240L215,240L215,240L214,240L214,239L213,239L213,239L213,238L213,238L212,238L212,238L212,237L212,236L211,234L211,234L211,233L210,232L210,232L209,232L209,232L208,232L208,232L208,232L208,233L208,233L208,233L208,233L208,233L207,234L206,234L206,234L206,235L205,235L205,235L203,234L202,234L202,234L201,234L201,234L200,234L199,235L199,236L199,236L199,236L199,236L198,236L198,236L198,235L197,234L197,234L196,234L196,234L196,235L195,235L195,235L194,235L194,235L193,234L193,234L193,234L193,233L193,233Z",250,195],"MR":["M158,178L158,179L158,179L158,178L158,178L158,177L158,177ZM187,215L187,215L186,214L186,214L185,213L185,213L184,212L184,212L184,212L183,212L183,211L183,211L183,211L183,210L182,210L182,210L182,210L182,209L181,209L181,209L181,209L180,208L180,207L180,206L179,206L179,205L179,205L179,205L179,205L178,205L178,205L177,205L177,205L177,205L176,205L176,205L176,204L175,204L175,204L175,203L173,202L171,201L170,201L169,201L168,201L168,201L168,201L168,201L167,201L167,201L167,202L167,202L165,202L164,202L164,202L163,202L161,202L160,202L160,202L160,202L159,202L159,203L158,204L158,204L158,204L157,205L157,207L157,207L157,204L157,203L158,202L158,199L159,197L160,194L161,192L161,189L160,187L160,186L159,184L159,182L158,181L157,181L158,181L158,181L159,180L158,180L159,178L159,176L159,175L159,174L159,173L158,171L157,171L157,171L157,171L157,171L156,171L156,170L155,168L154,168L154,168L154,168L153,170L153,169L154,168L154,167L154,166L155,166L157,166L158,166L160,166L161,166L163,166L165,166L166,166L168,166L170,166L171,166L173,166L175,166L176,166L178,166L179,166L181,166L182,166L182,165L182,164L182,163L182,162L182,161L182,160L182,159L182,158L182,157L181,157L181,156L181,155L181,155L181,154L182,153L183,152L184,152L185,151L185,151L187,151L188,150L189,150L189,150L189,149L189,148L189,147L189,146L189,145L189,144L189,142L189,141L189,140L189,139L189,138L189,137L189,136L189,135L189,134L189,133L189,132L189,131L189,130L190,130L192,130L193,130L194,130L196,130L197,130L198,130L200,130L201,130L202,130L204,130L205,130L206,130L208,130L209,130L210,130L211,130L213,130L213,129L213,128L213,126L213,124L213,122L213,121L213,119L214,120L216,121L217,122L218,123L220,124L221,125L222,126L224,127L225,127L226,128L228,129L229,130L230,131L232,132L233,133L234,134L235,134L237,135L239,137L240,138L238,138L235,138L232,138L230,138L228,138L228,139L228,141L228,143L229,145L229,147L229,149L229,151L229,153L230,155L230,157L230,159L230,161L230,163L231,164L231,166L231,168L231,170L231,172L232,174L232,176L232,178L232,180L232,181L233,183L233,185L233,187L233,189L233,191L234,193L234,194L234,196L234,198L234,200L235,202L235,203L237,204L236,206L236,208L235,210L234,210L233,210L231,210L230,210L228,210L227,210L225,210L224,210L222,210L221,210L219,210L218,210L217,210L215,210L214,210L212,210L211,210L209,210L209,210L208,209L208,208L208,208L208,209L207,209L208,210L207,210L207,210L205,210L204,211L203,211L202,210L202,210L201,210L200,210L199,210L199,210L198,210L198,211L197,212L197,212L196,212L195,211L194,209L193,209L193,209L192,209L192,210L191,210L191,211L191,212L190,212L190,213L190,214L189,215L189,215L189,215Z",201,173],"MA":["M259,54L259,55L259,56L261,57L262,57L262,58L262,58L262,59L262,59L262,60L262,60L262,60L262,61L263,62L263,64L262,65L262,66L263,66L263,68L263,70L263,71L264,72L264,74L264,74L265,75L265,75L266,76L267,76L267,77L266,78L266,78L266,79L266,80L266,80L266,80L264,80L263,80L262,80L260,80L259,80L257,80L257,80L255,80L254,80L254,80L254,81L254,81L253,82L253,82L250,83L249,84L248,83L248,83L247,84L247,84L247,85L247,85L248,86L248,86L248,87L247,87L247,88L248,88L248,88L248,88L249,88L249,89L249,89L249,90L248,90L247,90L246,90L245,91L244,92L242,92L242,93L241,93L239,94L239,95L238,96L237,97L236,98L235,98L234,99L232,99L231,99L230,99L229,99L229,99L229,99L228,99L228,99L228,100L228,100L228,101L228,101L227,101L227,101L226,101L224,101L224,101L224,101L223,101L222,102L222,102L221,102L220,103L220,103L218,104L218,105L216,106L215,106L215,107L214,108L213,108L213,108L213,109L213,110L213,111L213,113L213,115L213,116L212,116L212,117L212,117L212,118L212,118L212,118L212,119L212,119L212,120L212,120L212,121L212,121L211,121L211,121L210,121L209,121L209,121L208,121L208,121L207,121L207,122L206,122L205,123L205,123L204,123L204,123L203,122L203,122L203,123L202,123L202,123L201,123L200,122L200,122L199,122L198,122L198,122L197,122L196,122L195,122L195,122L194,123L194,123L194,124L194,124L194,125L194,125L193,126L193,126L193,127L192,127L192,127L192,128L191,128L191,129L191,129L190,129L190,129L189,129L189,130L189,130L189,130L189,131L189,131L188,132L188,133L188,133L188,134L187,136L187,137L187,138L186,139L186,139L186,139L185,140L185,140L184,140L184,141L183,141L183,142L182,142L182,142L181,143L181,144L181,145L180,145L180,146L179,146L179,146L178,146L178,147L177,147L176,147L176,148L176,148L175,149L175,150L175,151L174,152L174,153L174,154L174,155L174,156L174,157L174,158L174,158L173,159L173,159L172,160L172,160L172,161L171,161L171,162L171,162L171,162L171,163L171,163L170,164L170,165L169,165L168,165L167,165L166,165L165,165L164,165L163,165L161,165L161,165L160,165L157,165L156,165L154,165L154,165L154,162L155,160L156,159L157,158L158,156L159,154L159,154L160,153L159,152L160,151L161,150L161,149L162,147L162,147L162,147L162,147L162,148L161,148L161,147L162,147L162,146L164,145L167,142L168,141L169,140L169,139L169,136L169,134L170,133L171,131L171,130L172,128L172,128L173,127L174,126L175,126L177,125L178,124L179,123L179,121L180,118L181,117L181,117L182,116L183,114L184,114L186,114L189,113L193,111L193,111L194,109L196,108L199,106L200,105L202,103L203,100L205,99L205,98L206,97L206,95L206,94L205,93L205,92L204,92L205,90L205,89L205,86L206,83L208,80L209,79L209,77L209,76L212,73L214,71L214,70L216,69L221,67L224,65L226,64L227,63L229,57L232,49L233,48L234,48L235,48L235,48L236,47L237,47L237,48L237,49L237,50L238,51L240,53L242,54L244,54L246,53L248,53L248,53L249,53L251,53L252,53L253,53L254,52L254,52L254,53L254,53L254,54L254,54L255,54L256,54L257,54Z",215,97],"MZ":["M497,485L498,484L499,483L500,482L501,480L502,479L504,478L505,477L505,476L505,476L505,475L506,474L506,473L506,472L506,471L506,471L507,470L508,469L508,468L509,466L509,466L509,465L509,465L508,464L508,463L508,462L508,461L508,460L508,460L508,459L508,459L507,459L507,458L507,458L507,458L508,457L508,457L509,457L509,456L509,455L509,454L509,454L509,453L509,453L509,452L509,450L509,447L509,446L508,444L508,443L509,442L509,442L509,442L508,442L507,442L507,441L505,440L504,440L502,440L500,438L499,438L498,438L497,437L495,437L492,436L491,436L491,436L491,435L491,434L491,433L490,432L490,431L490,430L490,430L490,429L490,429L491,428L492,428L493,428L494,427L496,427L497,426L499,426L499,426L500,425L502,425L503,425L504,424L504,424L506,423L508,423L509,422L511,422L511,422L512,424L513,425L514,426L514,426L514,426L515,426L516,425L517,425L517,425L518,425L519,425L519,425L520,426L520,427L520,429L520,429L520,430L520,431L519,433L519,433L519,434L518,435L518,435L518,436L518,436L519,437L519,437L519,437L519,438L519,438L520,439L520,439L521,440L522,441L523,442L524,443L524,443L524,443L524,444L524,444L524,444L524,445L524,445L525,445L525,445L526,445L525,442L525,441L525,441L525,441L525,440L525,439L526,438L526,438L526,438L528,437L529,437L529,437L529,436L529,434L529,432L529,431L529,429L530,428L530,428L530,427L528,425L527,423L526,422L525,421L524,419L523,418L522,418L521,418L521,418L520,417L520,416L520,415L520,414L520,412L520,411L519,410L519,409L519,408L519,408L520,407L520,406L520,406L521,405L521,404L521,404L522,404L523,404L525,404L526,404L527,404L527,404L527,404L528,404L528,404L529,403L530,403L531,404L532,404L532,405L533,405L534,405L535,405L536,404L537,404L538,404L538,404L539,405L539,405L540,405L542,405L543,404L544,403L544,403L544,402L544,402L545,402L546,402L547,402L548,403L549,402L550,402L552,401L553,401L554,401L555,400L556,400L557,400L558,399L559,399L560,398L562,397L562,396L563,397L563,397L563,398L563,398L563,399L563,399L563,400L563,400L563,400L563,401L562,402L562,402L562,403L562,405L563,406L563,407L563,407L563,408L563,409L563,410L563,411L563,411L563,412L563,413L563,413L562,414L562,414L562,414L563,414L563,415L563,415L563,416L563,417L563,417L563,418L563,418L563,419L563,421L563,423L563,423L564,423L564,423L564,424L564,425L564,425L564,426L564,425L565,425L565,425L565,426L565,426L565,426L565,427L565,428L565,428L564,429L564,429L564,430L564,430L563,430L564,431L564,431L563,433L561,435L561,436L560,436L560,437L560,437L559,438L558,438L558,439L558,440L557,440L556,441L554,442L553,443L553,444L552,444L551,444L550,444L550,444L550,444L549,444L548,445L546,446L545,446L545,446L544,447L541,448L539,449L538,451L538,451L537,451L537,452L537,452L536,454L534,455L534,456L534,457L533,457L533,457L532,457L532,458L532,458L531,458L530,458L530,459L528,460L526,463L523,465L523,465L522,465L521,464L521,464L521,465L522,465L522,466L522,467L521,469L521,470L522,471L523,471L523,473L524,475L524,477L525,479L525,480L526,482L526,484L526,485L526,485L526,485L526,484L526,483L527,483L527,483L527,483L527,484L527,484L527,485L527,487L527,488L528,489L527,491L526,495L526,496L526,496L527,496L527,495L527,495L527,496L527,498L527,498L525,500L525,501L523,502L521,503L515,505L513,506L512,507L509,509L508,510L507,511L507,512L506,513L507,513L507,514L508,514L508,515L508,515L509,514L509,513L509,513L509,515L508,519L508,520L508,520L506,520L506,520L505,520L504,519L503,519L503,517L503,516L503,516L502,515L503,514L503,514L503,513L502,513L502,512L502,512L502,511L502,510L502,508L502,507L502,505L502,504L502,502L502,501L502,500L502,500L502,499L501,497L501,496L500,495L500,495L500,495L499,494L499,493L499,493L499,491L498,489L498,488L498,486L497,485L497,485ZM521,407L521,407L521,407L520,407L520,407L521,408L521,408ZM521,408L522,408L522,408L522,407L522,407L521,407L521,407L521,408L521,408L521,408Z",527,447],"NA":["M441,449L442,448L444,448L446,448L447,448L447,447L451,448L452,448L452,448L453,449L454,450L454,450L452,450L451,450L449,452L449,452L448,451L448,451L447,452L446,452L445,453L445,453L444,453L443,455L443,455L442,455L442,455L442,454L441,453L440,452L440,451L440,451L439,451L436,452L434,452L431,453L428,453L426,454L424,454L424,455L424,458L424,461L424,464L424,468L424,471L424,474L424,477L424,480L424,481L424,482L423,482L420,482L418,482L417,482L417,483L417,486L417,488L417,490L417,492L417,495L417,497L417,499L417,501L417,503L417,503L417,506L417,510L417,513L417,517L417,521L417,524L417,528L417,531L417,532L416,532L415,533L414,533L413,534L413,535L412,535L412,535L412,536L411,536L411,536L410,536L409,536L407,536L405,536L403,536L402,535L401,535L400,535L400,535L399,534L398,534L398,533L398,533L398,532L398,532L398,532L398,531L398,531L397,531L397,530L397,530L397,529L396,529L395,529L395,530L394,530L394,531L394,531L394,532L394,532L394,533L393,532L393,533L392,533L392,534L391,533L388,531L388,530L386,528L384,524L383,523L383,521L382,519L382,518L382,518L382,517L382,516L381,515L381,512L380,511L380,509L380,508L380,507L380,505L380,503L379,501L378,499L378,497L378,494L378,493L378,492L377,490L377,489L377,488L377,489L378,489L378,488L378,487L377,485L376,483L374,480L373,479L373,478L370,473L369,470L368,468L367,467L363,458L362,457L361,455L360,455L360,453L358,451L358,450L358,447L358,446L359,446L360,445L361,445L361,445L362,445L363,445L364,445L365,445L366,445L366,444L367,444L368,444L368,444L369,444L370,444L370,444L371,445L372,446L373,446L374,447L374,447L374,447L374,447L376,447L377,447L379,447L381,447L384,447L387,447L389,447L392,447L395,447L398,447L400,447L401,447L403,447L405,447L406,447L406,447L406,447L407,448L408,449L409,450L409,450L410,450L411,450L412,450L414,450L416,450L418,450L420,451L420,451L421,451L422,452L423,451L425,451L426,451L427,451L427,451L429,451L431,451L433,450L436,450L439,449Z",397,484],"NE":["M371,223L370,223L369,223L368,224L367,224L366,225L365,225L365,226L364,227L363,227L362,227L361,227L360,227L358,226L356,226L356,225L353,225L349,226L347,226L347,226L346,227L345,227L343,229L340,229L338,229L337,229L335,228L332,226L331,226L330,226L330,226L327,227L326,227L326,227L325,228L325,228L324,228L324,228L324,228L323,227L322,225L322,225L321,224L320,224L319,223L319,223L319,223L316,222L314,222L313,222L313,222L312,222L311,223L310,223L309,222L308,223L307,223L306,223L305,224L304,224L304,225L304,228L303,228L303,230L301,231L301,231L301,232L300,234L300,235L301,236L300,236L300,236L300,237L301,237L301,237L301,237L300,238L300,237L299,236L299,236L298,236L298,235L297,234L295,233L295,233L295,233L294,233L294,233L293,233L293,233L292,233L291,234L291,234L292,235L292,236L291,236L290,234L290,233L289,233L289,233L289,233L290,232L290,232L290,232L290,232L290,231L290,231L290,230L289,230L289,230L289,230L288,231L287,231L287,231L286,231L285,230L284,229L282,228L282,228L282,228L282,227L282,226L282,225L282,226L283,226L283,225L283,225L282,225L282,224L281,224L281,224L281,223L280,223L280,223L280,223L279,223L278,222L278,221L277,220L277,220L277,219L277,219L276,218L276,217L276,216L276,215L276,214L276,214L276,214L277,213L278,214L280,214L281,213L281,213L283,212L284,211L286,211L288,211L290,211L292,211L294,211L296,211L296,210L296,210L296,210L298,210L300,211L300,210L301,209L302,208L302,208L302,208L302,207L302,207L303,206L303,206L303,205L304,203L304,202L304,200L305,199L305,199L305,196L305,194L305,192L305,190L305,188L305,186L305,184L305,183L306,182L308,182L310,181L313,181L316,180L316,180L318,178L319,177L321,176L323,174L324,173L326,171L328,169L330,168L334,166L338,163L341,161L345,159L349,156L352,154L356,151L360,149L363,150L367,151L370,152L371,152L373,154L376,156L376,156L376,156L378,155L381,153L382,158L383,161L383,164L383,164L383,165L383,165L386,169L385,169L385,171L386,171L388,173L388,173L388,174L387,176L387,177L386,180L386,182L386,185L386,189L385,192L385,196L385,199L383,201L380,205L377,208L375,210L373,214L372,216L371,217L370,218L371,220Z",342,195],"NG":["M371,223L373,224L374,226L375,227L375,231L375,231L375,232L376,232L376,233L376,233L377,233L378,233L378,234L378,234L379,234L379,234L379,235L378,237L378,237L378,238L378,239L378,239L378,239L377,240L376,241L375,241L375,241L374,241L373,242L372,243L371,245L370,247L370,249L369,250L369,250L369,250L369,251L369,252L368,253L368,253L367,253L367,254L366,255L366,256L366,257L366,258L366,258L365,259L365,259L364,260L363,260L362,261L362,262L362,263L361,265L360,266L360,267L360,267L359,268L359,269L358,269L359,270L359,270L359,271L358,271L358,272L357,272L357,272L357,274L357,274L356,274L356,275L355,275L355,275L354,275L354,275L353,275L353,274L353,273L353,273L352,272L351,271L350,271L350,271L350,271L349,272L349,272L349,272L348,272L347,272L347,272L347,272L347,271L346,272L345,273L344,273L344,273L344,274L343,275L343,275L342,276L342,276L341,276L340,277L339,278L339,279L338,280L338,281L338,282L337,284L337,285L336,286L336,287L335,287L335,287L335,288L335,287L334,287L334,287L333,286L333,286L334,288L334,289L332,289L330,289L329,289L328,289L328,288L328,288L328,289L328,289L326,289L326,288L325,288L325,288L325,288L326,288L326,289L325,290L324,290L323,290L323,289L323,288L323,288L323,288L323,288L323,289L323,289L323,290L323,290L322,290L322,290L322,290L322,290L321,289L321,290L321,290L321,290L319,291L319,291L319,290L319,290L319,290L319,290L319,291L319,291L318,291L317,290L317,290L316,290L314,288L314,288L314,287L313,286L313,285L313,285L313,285L314,285L313,284L313,284L313,284L313,283L313,283L314,283L314,283L314,282L313,283L312,282L312,282L312,282L312,282L313,282L313,281L313,281L313,281L313,281L313,281L312,281L312,281L311,281L311,281L311,280L311,280L311,280L309,278L308,277L306,276L304,276L299,276L299,275L299,275L300,275L301,274L301,274L300,275L299,275L298,276L294,276L294,276L294,275L294,274L294,274L294,273L294,273L294,272L294,271L294,271L294,271L294,270L294,269L294,268L294,268L294,268L294,267L294,267L294,266L294,265L294,265L294,264L294,262L294,262L294,261L294,260L294,259L294,257L295,257L296,256L297,256L297,255L297,254L297,253L298,253L298,252L298,251L298,251L299,251L299,251L300,250L300,250L301,249L300,248L300,248L300,247L301,247L301,247L301,247L301,247L302,247L302,245L302,245L301,244L301,244L301,243L301,242L301,242L301,241L301,241L299,240L299,239L300,238L300,238L301,237L301,237L301,237L300,237L300,236L300,236L301,236L300,235L300,234L301,232L301,231L301,231L303,230L303,228L304,228L304,225L304,224L305,224L306,223L307,223L308,223L309,222L310,223L311,223L312,222L313,222L313,222L314,222L316,222L319,223L319,223L319,223L320,224L321,224L322,225L322,225L323,227L324,228L324,228L324,228L325,228L325,228L326,227L326,227L327,227L330,226L330,226L331,226L332,226L335,228L337,229L338,229L340,229L343,229L345,227L346,227L347,226L347,226L349,226L353,225L356,225L356,226L358,226L360,227L361,227L362,227L363,227L364,227L365,226L365,225L366,225L367,224L368,224L369,223L370,223Z",332,253],"GW":["M156,233L156,233L157,233L158,233L158,232L159,232L160,232L162,232L164,232L165,231L167,230L168,230L170,230L173,230L175,230L177,230L177,231L177,232L177,232L177,233L177,233L177,233L176,233L176,234L175,234L175,234L176,234L176,235L176,235L177,235L177,236L177,236L177,237L175,238L174,238L173,238L173,238L172,239L171,239L170,239L170,239L170,240L168,242L168,243L168,243L167,242L168,242L167,242L167,242L166,242L166,241L166,241L166,241L165,241L165,241L165,240L166,240L165,240L165,240L165,240L165,240L165,239L166,238L167,238L168,238L167,238L166,238L166,238L165,238L165,238L164,237L164,237L165,236L165,236L167,236L167,236L167,236L168,236L167,236L167,236L167,236L165,236L164,236L163,237L162,237L161,237L162,236L161,236L161,236L160,236L159,235L159,235L159,234L159,234L159,234L159,234L158,234ZM160,242L160,242L159,242L159,242L160,242L160,242L160,241L160,241L160,241L160,241L161,242L160,242ZM162,242L162,242L161,242L161,242L161,242L161,241L161,241L162,241L162,241ZM163,241L163,241L163,241L162,241L163,241L163,240L163,240L163,240L163,241L163,241ZM164,239L164,239L164,239L164,238L165,238L165,238L164,239ZM162,239L161,239L161,239L161,239L161,239L161,238L162,238Z",168,235],"RW":["M485,331L485,331L487,331L487,331L487,332L487,332L487,332L488,332L489,331L489,331L489,330L490,330L490,329L491,329L491,329L491,329L492,329L491,329L491,329L492,330L492,331L493,331L493,332L494,332L494,333L494,334L494,335L494,336L494,336L494,337L494,338L494,338L493,338L493,338L493,338L492,338L492,338L492,338L491,338L491,338L490,338L490,338L489,338L489,338L489,338L489,338L488,338L487,338L487,339L487,340L487,341L486,341L486,341L485,341L484,341L484,341L483,341L483,340L482,340L482,340L481,340L481,340L481,341L480,340L480,340L480,339L480,339L480,338L480,338L481,338L482,337L482,337L482,336L482,335L482,334L482,334L482,333L483,333L483,332L484,332L484,332L485,331Z",487,335],"ST":["M327,310L327,310L327,310L327,310L327,309L327,309L328,309L328,309L328,310ZM322,320L321,321L321,321L321,320L321,320L321,319L321,319L322,318L322,318L323,319L323,320Z",322,318],"SN":["M187,215L188,216L188,217L188,217L188,218L189,218L189,219L189,219L189,220L189,221L189,221L190,222L190,222L189,222L189,223L189,223L190,224L190,225L190,225L190,225L191,226L191,226L191,225L191,225L192,225L192,225L192,226L192,226L193,227L193,227L193,228L193,228L194,228L193,229L194,230L193,231L193,231L193,231L194,232L194,232L193,232L192,232L191,232L190,232L189,232L188,233L187,233L186,233L186,233L186,233L185,232L184,232L184,232L183,232L183,231L183,232L182,232L182,232L182,232L182,231L182,231L182,231L182,231L181,231L181,231L180,231L179,230L177,230L175,230L173,230L170,230L168,230L167,230L165,231L164,232L162,232L160,232L159,232L158,232L158,233L157,233L156,233L156,233L156,232L155,232L156,231L156,231L157,231L157,231L158,231L158,231L158,231L157,230L157,230L156,230L156,231L156,231L156,231L155,231L155,230L156,230L155,229L156,228L155,228L156,227L156,227L158,227L159,227L161,227L162,227L162,226L163,226L163,225L165,225L166,225L166,225L167,224L167,224L167,224L167,224L168,224L168,225L169,225L169,225L170,225L172,226L173,226L175,226L176,226L176,225L176,225L175,224L174,224L174,224L173,224L173,224L172,224L172,224L171,224L170,223L170,223L168,222L168,222L167,222L166,222L165,223L164,224L163,224L161,224L159,224L157,224L157,223L156,222L156,222L155,221L156,221L156,221L157,220L156,220L156,221L155,221L155,220L155,219L154,218L153,217L153,216L152,216L151,215L151,215L151,216L150,215L151,215L153,214L155,211L157,208L157,207L157,207L157,205L158,204L158,204L158,204L159,203L159,202L160,202L160,202L160,202L161,202L163,202L164,202L164,202L165,202L167,202L167,202L167,201L167,201L168,201L168,201L168,201L168,201L169,201L170,201L171,201L173,202L175,203L175,204L175,204L176,204L176,205L176,205L177,205L177,205L177,205L178,205L178,205L179,205L179,205L179,205L179,205L179,206L180,206L180,207L180,208L181,209L181,209L181,209L182,209L182,210L182,210L182,210L183,210L183,211L183,211L183,211L183,212L184,212L184,212L184,212L185,213L185,213L186,214L186,214L187,215Z",172,218],"SL":["M202,261L202,261L201,262L201,263L201,263L200,263L199,264L199,265L199,266L199,266L197,267L196,268L196,268L195,269L195,270L194,271L193,272L193,272L193,272L191,271L190,270L187,269L186,269L186,268L186,267L186,267L186,266L186,266L185,266L184,266L184,266L183,265L183,265L183,264L183,263L182,263L181,263L181,262L180,261L180,261L181,261L181,261L182,261L182,260L183,260L183,260L183,259L183,260L182,260L181,260L181,260L181,259L181,259L181,258L182,258L182,258L181,258L180,257L180,257L181,256L181,257L181,257L182,256L182,256L182,256L183,255L183,255L184,254L184,253L185,253L185,253L185,252L185,252L185,252L186,251L186,251L186,251L187,250L188,251L190,250L190,250L191,250L193,250L195,250L195,250L195,250L196,251L196,251L197,252L197,253L198,254L199,255L199,255L199,255L198,256L198,256L198,256L198,256L199,257L199,257L199,258L200,259L200,259L200,259L199,260L199,261L199,262L199,262L199,262L199,262L199,262L200,262L200,262L201,261L201,261ZM186,268L185,268L185,268L183,267L183,267L185,267L185,267L186,267L186,268Z",191,260],"SO":["M570,333L570,333L570,332L569,332L568,330L567,329L566,327L566,326L566,323L566,317L566,311L566,305L566,302L566,301L566,301L567,300L569,298L571,296L572,294L572,293L573,293L573,292L575,291L576,291L579,291L579,290L580,290L580,290L580,289L581,288L583,287L584,287L585,287L586,286L587,286L587,286L588,286L590,286L592,286L594,286L594,286L596,285L598,282L599,281L601,279L603,277L605,275L606,273L609,271L610,270L612,268L614,266L616,264L617,263L618,261L619,259L620,257L622,255L623,254L623,253L623,251L623,250L623,247L623,245L623,243L623,241L623,241L626,240L628,239L631,239L633,237L634,237L635,236L636,235L639,236L639,237L639,237L639,238L638,239L638,240L638,242L638,245L638,245L638,246L638,246L638,246L637,247L638,247L639,246L639,246L639,246L639,246L640,246L640,247L640,247L639,247L639,247L637,247L637,247L637,248L636,250L636,252L636,254L635,255L635,256L633,258L632,260L632,261L631,263L629,264L628,267L628,268L627,269L625,271L625,273L624,276L623,277L621,282L618,286L616,289L612,293L608,298L602,304L600,305L594,308L590,311L588,313L585,315L584,317L578,322L578,323L577,324L577,324L576,325L575,326L574,327L573,328L573,329L572,329L572,330L571,331L571,332Z",600,287],"ZA":["M483,483L484,483L486,483L487,483L489,484L491,484L493,484L494,484L496,484L496,484L497,485L497,485L497,485L498,486L498,488L498,489L499,491L499,493L499,493L499,494L500,495L500,495L500,495L501,496L501,497L502,499L502,500L502,500L502,501L502,502L502,504L502,505L502,507L502,508L502,510L502,511L502,512L502,512L502,513L501,513L500,512L498,511L498,511L497,511L497,512L496,513L495,514L495,515L494,516L494,516L494,518L494,519L494,519L494,519L495,520L495,522L497,523L498,523L500,523L502,523L502,522L502,520L502,519L502,519L503,519L503,519L504,519L505,520L506,520L506,520L508,520L508,520L508,521L507,524L507,526L506,530L505,533L504,534L502,536L502,536L501,536L501,536L497,540L496,542L495,544L494,546L493,549L491,551L490,553L488,556L487,557L486,557L484,559L482,562L480,564L477,567L475,568L473,570L472,571L469,573L467,574L464,576L463,576L459,576L458,576L457,577L457,579L456,579L456,579L454,578L452,578L452,579L451,580L450,580L447,579L443,578L442,578L441,579L440,579L438,579L436,579L435,579L434,579L433,579L430,582L428,582L426,582L426,582L424,582L424,582L423,582L422,582L421,583L420,583L417,585L416,585L416,585L414,585L413,584L412,584L412,583L412,583L412,582L411,582L411,582L410,582L409,581L409,582L409,582L409,581L409,581L409,580L408,579L408,579L408,579L407,579L406,579L406,579L406,580L406,582L406,581L405,580L405,579L405,578L406,578L406,577L406,576L405,574L404,574L404,573L403,572L403,571L402,570L402,570L402,569L402,568L402,568L403,568L404,568L404,567L405,566L405,564L405,563L404,559L404,559L402,556L400,553L398,549L397,546L395,540L394,537L392,534L392,534L392,533L393,533L393,532L394,533L394,532L394,532L394,531L394,531L394,530L395,530L395,529L396,529L397,529L397,530L397,530L397,531L398,531L398,531L398,532L398,532L398,532L398,533L398,533L398,534L399,534L400,535L400,535L401,535L402,535L403,536L405,536L407,536L409,536L410,536L411,536L411,536L412,536L412,535L412,535L413,535L413,534L414,533L415,533L416,532L417,532L417,531L417,528L417,524L417,521L417,517L417,513L417,510L417,506L417,503L417,503L419,505L420,506L420,507L421,509L422,511L422,512L423,513L423,513L423,514L423,514L422,515L422,515L421,516L421,517L421,519L422,519L422,520L423,519L424,519L424,520L427,519L428,519L429,520L429,519L429,519L430,518L430,518L430,518L431,518L432,517L433,516L434,515L435,514L435,514L436,513L436,512L437,510L437,510L437,508L438,508L438,507L439,507L439,507L440,507L441,507L442,508L443,508L444,509L445,510L445,510L446,510L447,510L448,511L448,511L449,511L451,511L451,511L452,511L453,511L454,511L455,511L456,511L456,510L457,510L457,508L457,507L458,506L458,504L459,503L459,503L460,503L460,502L462,502L463,502L463,501L464,500L465,499L465,499L466,495L467,495L467,494L468,493L468,493L468,493L469,493L469,492L470,492L471,492L471,491L471,491L472,491L472,491L472,490L472,490L473,490L473,490L473,489L474,488L475,487L476,486L478,486L479,486L480,485L480,485L481,484L482,483ZM479,546L480,545L481,545L481,545L482,544L482,543L482,543L482,542L483,542L483,541L483,540L484,539L484,539L483,539L483,538L483,538L483,537L482,537L481,536L480,536L480,535L480,535L479,534L479,534L478,534L478,533L478,534L477,534L475,534L474,535L473,536L473,536L472,536L471,537L471,538L470,539L470,539L470,539L470,540L469,541L469,541L468,541L467,542L467,542L467,542L467,543L468,544L468,545L468,545L469,546L469,546L469,547L469,547L469,548L470,548L470,548L470,548L470,548L471,548L471,549L471,549L472,550L473,550L474,550L474,550L474,550L475,549L475,549L475,548L476,547L477,546L477,546L477,546L478,546L478,546L478,546Z",453,538],"ZW":["M497,485L496,484L496,484L494,484L493,484L491,484L489,484L487,483L486,483L484,483L483,483L483,483L483,482L482,482L481,482L481,482L481,481L481,481L481,480L481,480L481,480L480,480L479,479L478,479L475,478L474,478L474,478L474,478L473,477L473,476L472,475L471,474L471,474L472,473L472,472L472,472L472,471L472,470L471,470L471,470L470,470L469,470L469,469L468,468L468,468L468,467L467,467L466,466L464,466L463,464L461,463L461,463L460,462L459,459L459,459L459,458L458,457L458,457L458,456L456,455L456,454L455,453L455,452L455,452L454,452L454,451L454,451L454,450L454,450L456,450L456,450L457,450L458,450L459,451L459,451L460,451L462,451L464,452L465,452L467,451L468,449L470,448L471,446L472,444L473,443L475,442L477,441L479,440L480,440L480,439L480,438L480,437L480,436L481,436L481,436L483,435L484,434L486,434L488,434L490,434L491,434L491,435L491,436L491,436L492,436L495,437L497,437L498,438L499,438L500,438L502,440L504,440L505,440L507,441L507,442L508,442L509,442L509,442L509,442L508,443L508,444L509,446L509,447L509,450L509,452L509,453L509,453L509,454L509,454L509,455L509,456L509,457L508,457L508,457L507,458L507,458L507,458L507,459L508,459L508,459L508,460L508,460L508,461L508,462L508,463L508,464L509,465L509,465L509,466L509,466L508,468L508,469L507,470L506,471L506,471L506,472L506,473L506,474L505,475L505,476L505,476L505,477L504,478L502,479L501,480L500,482L499,483L498,484Z",487,459],"SS":["M516,291L515,293L513,294L513,294L513,295L512,295L510,294L509,294L508,294L507,294L507,294L506,295L505,295L504,295L504,296L503,296L503,296L503,296L503,296L502,296L501,295L501,294L501,294L500,295L499,295L498,295L498,295L497,294L496,294L495,295L495,295L494,296L494,296L494,296L494,296L493,295L493,295L493,295L492,295L492,295L492,295L492,294L492,294L491,294L489,293L488,292L487,291L487,290L486,289L486,289L485,288L484,288L484,289L482,290L482,290L481,290L480,289L479,289L478,290L477,290L477,290L476,291L476,290L475,290L475,290L474,290L474,289L474,289L473,289L473,289L472,288L472,288L472,287L471,287L470,286L470,285L469,285L469,284L468,284L468,282L468,282L468,281L468,281L468,280L467,280L466,280L465,279L465,279L464,278L463,278L463,277L462,277L462,276L462,276L462,275L462,274L462,273L461,273L460,272L460,272L459,271L456,270L455,269L454,268L454,268L454,267L454,267L454,266L454,266L452,264L451,263L451,263L449,262L448,262L447,262L447,262L447,261L447,260L447,259L446,259L446,259L447,259L447,258L449,258L449,258L449,257L449,257L450,256L450,255L450,255L450,254L450,254L451,253L451,253L451,253L451,251L451,251L452,250L452,249L452,249L452,249L453,248L453,248L453,248L454,247L454,247L458,247L458,247L459,247L459,248L459,248L459,249L460,249L460,249L460,250L461,250L463,253L464,253L465,253L466,253L467,253L472,253L473,253L473,253L474,254L474,255L480,255L480,254L480,254L480,253L481,253L481,253L482,252L483,252L484,251L485,251L485,250L485,249L485,249L486,249L488,248L488,248L491,250L493,252L493,252L493,252L493,252L494,252L494,252L494,252L495,252L496,251L497,251L500,248L500,247L501,247L501,246L502,245L502,245L505,242L505,242L505,242L505,241L505,240L505,240L505,238L505,238L505,238L505,237L505,237L503,235L507,235L507,235L507,235L507,235L507,235L507,234L507,234L507,234L507,234L507,234L507,234L507,234L507,234L507,234L511,234L511,234L510,236L510,237L510,238L510,238L510,238L510,238L510,238L510,238L510,238L510,238L510,244L510,244L510,244L510,244L510,244L510,244L510,244L512,245L512,245L512,245L513,246L516,248L516,248L516,249L516,249L516,250L516,250L516,250L516,250L516,251L516,251L516,251L516,251L516,251L516,252L515,252L515,253L515,253L516,254L516,254L516,254L516,254L516,254L517,254L517,254L517,254L517,255L517,257L517,259L517,259L517,260L517,260L517,261L516,261L515,261L514,261L513,261L512,261L511,261L511,261L510,262L510,264L509,265L509,265L509,265L510,265L511,266L512,266L513,266L514,266L514,267L516,268L516,268L517,269L517,269L517,270L518,271L518,271L520,272L520,273L521,273L521,274L522,274L522,276L523,277L523,278L523,280L524,280L524,281L525,281L525,282L525,282L524,283L523,285L521,287L519,288L518,290Z",490,269],"SD":["M517,254L517,254L516,254L516,254L516,254L516,254L516,254L515,253L515,253L515,252L516,252L516,251L516,251L516,251L516,251L516,251L516,250L516,250L516,250L516,250L516,249L516,249L516,248L516,248L513,246L512,245L512,245L512,245L510,244L510,244L510,244L510,244L510,244L510,244L510,244L510,238L510,238L510,238L510,238L510,238L510,238L510,238L510,238L510,237L510,236L511,234L511,234L507,234L507,234L507,234L507,234L507,234L507,234L507,234L507,234L507,234L507,235L507,235L507,235L507,235L507,235L503,235L505,237L505,237L505,238L505,238L505,238L505,240L505,240L505,241L505,242L505,242L505,242L502,245L502,245L501,246L501,247L500,247L500,248L497,251L496,251L495,252L494,252L494,252L494,252L493,252L493,252L493,252L493,252L491,250L488,248L488,248L486,249L485,249L485,249L485,250L485,251L484,251L483,252L482,252L481,253L481,253L480,253L480,254L480,254L480,255L474,255L474,254L473,253L473,253L472,253L467,253L466,253L465,253L464,253L463,253L461,250L460,250L460,249L460,249L459,249L459,248L459,248L459,247L458,247L458,247L454,247L454,247L453,248L453,248L453,248L452,249L452,249L452,249L452,250L451,251L451,251L451,253L451,253L451,253L450,254L450,254L450,255L450,255L450,256L449,257L449,257L449,258L449,258L447,258L447,259L446,259L446,259L446,259L445,259L443,259L442,259L442,258L442,257L442,257L442,257L441,257L441,256L442,255L443,255L443,253L443,252L443,251L442,250L441,249L440,247L440,246L438,244L438,244L437,243L437,242L438,241L438,241L438,240L437,240L437,240L436,239L436,239L436,239L435,238L435,238L435,235L435,235L435,235L434,235L434,234L434,233L434,232L434,231L434,230L433,230L432,230L431,230L431,230L430,230L430,230L430,230L430,229L430,228L431,227L432,226L433,226L433,226L433,225L433,225L433,224L432,223L432,223L432,222L432,222L432,221L433,221L433,221L433,220L434,220L435,220L435,220L435,219L435,219L434,219L434,218L434,217L434,217L434,217L434,216L434,216L435,216L436,216L436,215L436,215L436,214L436,214L437,213L437,213L437,213L438,212L438,212L438,211L438,209L438,209L439,208L440,208L441,208L442,208L443,208L445,208L445,208L445,208L445,208L445,207L445,203L445,200L445,197L445,193L445,190L445,187L445,183L445,180L445,179L445,178L445,177L445,176L447,176L449,176L450,176L452,176L452,176L452,176L452,176L452,176L452,172L452,168L452,165L452,161L455,161L458,161L460,161L463,161L466,161L469,161L471,161L474,161L477,161L479,161L482,161L485,161L488,161L490,161L493,161L496,161L497,161L497,161L498,159L498,159L498,159L499,160L498,160L498,161L499,161L502,161L504,161L506,161L509,161L511,161L513,161L516,161L518,161L520,161L523,161L525,161L527,161L530,161L532,161L534,161L537,161L537,163L537,164L538,166L539,167L540,168L540,168L540,168L539,168L539,168L539,169L539,169L539,171L539,172L539,173L539,175L540,178L539,179L540,183L541,185L541,185L542,186L543,186L544,187L545,188L546,189L546,189L547,189L547,189L547,189L549,191L549,191L549,192L548,192L548,193L548,193L547,193L547,193L547,194L547,194L547,194L546,194L546,194L546,194L546,195L545,195L544,195L544,195L544,195L543,195L543,195L543,195L542,196L542,196L542,196L541,196L541,198L541,198L540,198L539,198L539,198L538,198L538,198L538,198L538,200L538,200L537,201L537,201L537,203L537,204L536,206L536,206L536,207L535,208L535,211L534,212L534,212L534,214L534,215L534,217L534,219L534,221L534,222L533,223L533,224L533,225L533,225L532,226L532,227L532,229L532,229L531,230L531,230L531,230L529,230L529,230L528,231L528,231L527,233L526,234L525,236L524,237L524,237L524,238L524,240L523,241L523,241L523,243L523,244L523,244L522,244L522,244L521,244L521,244L520,243L520,244L519,244L519,245L518,246L519,248L519,248L518,249L518,250L518,251L517,252L517,253Z",488,205],"EH":["M213,116L213,118L213,119L213,121L213,122L213,124L213,126L213,128L213,129L213,130L211,130L210,130L209,130L208,130L206,130L205,130L204,130L202,130L201,130L200,130L198,130L197,130L196,130L194,130L193,130L192,130L190,130L189,130L189,131L189,132L189,133L189,134L189,135L189,136L189,137L189,138L189,139L189,140L189,141L189,142L189,144L189,145L189,146L189,147L189,148L189,149L189,150L189,150L188,150L187,151L185,151L185,151L184,152L183,152L182,153L181,154L181,155L181,155L181,156L181,157L182,157L182,158L182,159L182,160L182,161L182,162L182,163L182,164L182,165L182,166L181,166L179,166L178,166L176,166L175,166L173,166L171,166L170,166L168,166L166,166L165,166L163,166L161,166L160,166L158,166L157,166L155,166L154,166L154,167L154,168L153,169L153,170L153,170L154,166L154,165L154,165L156,165L157,165L160,165L161,165L161,165L163,165L164,165L165,165L166,165L167,165L168,165L169,165L170,165L170,164L171,163L171,163L171,162L171,162L171,162L171,161L172,161L172,160L172,160L173,159L173,159L174,158L174,158L174,157L174,156L174,155L174,154L174,153L174,152L175,151L175,150L175,149L176,148L176,148L176,147L177,147L178,147L178,146L179,146L179,146L180,146L180,145L181,145L181,144L181,143L182,142L182,142L183,142L183,141L184,141L184,140L185,140L185,140L186,139L186,139L186,139L187,138L187,137L187,136L188,134L188,133L188,133L188,132L189,131L189,131L189,130L189,130L189,130L189,129L190,129L190,129L191,129L191,129L191,128L192,128L192,127L192,127L193,127L193,126L193,126L194,125L194,125L194,124L194,124L194,123L194,123L195,122L195,122L196,122L197,122L198,122L198,122L199,122L200,122L200,122L201,123L202,123L202,123L203,123L203,122L203,122L204,123L204,123L205,123L205,123L206,122L207,122L207,121L208,121L208,121L209,121L209,121L210,121L211,121L211,121L212,121L212,121L212,120L212,120L212,119L212,119L212,118L212,118L212,118L212,117L212,117L212,116Z",188,143],"SZ":["M502,512L502,513L503,513L503,514L503,514L502,515L503,516L503,516L503,517L503,519L503,519L502,519L502,519L502,520L502,522L502,523L500,523L498,523L497,523L495,522L495,520L494,519L494,519L494,519L494,518L494,516L494,516L495,515L495,514L496,513L497,512L497,511L498,511L498,511L500,512L501,513L502,513Z",498,517],"TG":["M281,243L281,243L281,244L280,245L280,247L280,247L280,247L281,248L283,249L284,250L284,250L284,252L284,253L284,254L284,254L285,255L286,256L286,257L286,259L286,260L286,262L286,264L286,266L286,269L286,271L286,271L286,272L286,273L286,273L286,274L286,274L286,274L287,275L287,276L286,277L286,277L284,277L283,278L283,277L283,277L282,277L282,277L282,277L282,276L281,276L281,276L280,275L280,275L280,275L280,274L279,274L279,273L279,273L278,272L278,272L278,272L278,271L279,271L279,271L279,271L279,270L279,269L279,269L278,268L278,268L278,268L278,267L279,266L279,263L279,263L279,262L280,262L280,262L279,261L278,260L278,259L277,259L277,259L278,258L278,258L278,258L278,257L278,256L278,255L278,254L278,254L278,254L278,253L277,253L277,254L277,254L276,254L276,254L277,253L276,253L277,253L277,253L277,253L277,253L277,252L277,252L277,252L277,252L277,252L277,251L277,251L277,250L277,248L277,248L277,248L277,248L276,247L276,246L275,246L275,246L274,245L274,245L274,245L274,244L275,243L275,242L275,242L274,242L276,242L278,243L278,243L278,243L279,243L279,243Z",281,260],"TN":["M356,71L356,71L356,73L356,73L356,74L356,75L357,76L357,77L356,77L355,78L354,79L353,79L352,80L351,81L351,81L350,81L350,82L350,83L349,83L348,83L348,84L347,84L347,85L347,85L347,87L347,89L348,90L348,90L347,91L347,92L346,93L345,94L345,94L344,95L343,95L342,96L342,94L342,92L341,91L341,88L340,86L340,84L339,82L339,80L339,80L338,79L336,78L335,77L334,76L334,75L333,73L332,72L332,72L331,71L330,70L330,70L329,69L329,68L328,66L328,65L328,64L328,63L328,63L330,62L330,60L331,60L332,60L332,59L333,58L333,58L333,57L334,55L334,55L334,54L334,53L334,52L334,50L334,50L334,49L333,48L333,48L334,46L334,45L334,43L334,43L334,43L333,42L333,42L333,42L334,41L335,40L335,40L336,39L336,39L336,38L337,38L339,36L340,36L344,35L344,35L345,35L344,35L344,36L345,37L345,36L345,36L345,35L346,35L346,35L347,36L347,37L348,39L348,40L349,40L349,40L350,39L351,38L353,37L353,37L353,38L354,39L353,39L353,40L351,42L350,43L349,44L349,44L349,45L349,46L350,48L351,48L351,49L353,50L353,51L353,51L353,52L354,53L353,55L352,56L351,58L350,59L347,61L347,62L346,62L346,63L346,63L347,65L348,66L349,67L351,67L351,67L351,68L352,68L352,68L353,67L353,68L354,69L355,70L355,70L355,70L354,70L355,70L355,71L356,71ZM353,66L352,66L352,67L352,67L351,66L351,66L351,66L351,65L351,65L352,65L353,65L353,66L353,66L353,66Z",343,62],"UG":["M516,328L515,328L514,328L512,328L511,328L510,328L509,328L507,328L506,328L505,328L504,328L502,328L501,328L500,328L498,328L497,328L496,328L495,328L494,328L494,328L494,328L493,328L493,329L492,329L492,329L492,329L491,329L491,329L491,329L490,329L490,330L489,330L489,331L489,331L488,332L487,332L487,332L487,332L487,331L487,331L485,331L485,331L485,331L485,329L485,328L485,328L485,327L485,326L485,325L485,324L486,322L486,322L486,321L486,320L486,320L487,319L487,318L487,318L487,316L487,316L488,315L488,315L489,314L490,313L490,313L491,312L491,312L495,309L496,308L497,307L497,306L497,306L497,306L496,305L496,305L496,305L496,305L495,305L495,304L495,304L494,304L493,304L493,303L493,302L494,301L494,301L494,300L494,300L494,300L493,300L493,299L494,298L494,297L494,297L494,297L494,296L494,296L495,295L495,295L496,294L497,294L498,295L498,295L499,295L500,295L501,294L501,294L501,295L502,296L503,296L503,296L503,296L503,296L504,296L504,295L505,295L506,295L507,294L507,294L508,294L509,294L510,294L512,295L513,295L513,294L513,294L515,293L516,291L517,294L518,294L518,294L518,294L518,295L519,295L519,295L520,296L519,297L519,297L520,299L520,299L521,300L522,301L522,301L522,302L522,303L522,303L523,303L523,304L523,304L523,305L523,307L523,308L523,309L523,309L523,310L523,310L523,310L522,311L522,311L522,311L522,312L522,312L522,312L522,313L521,313L521,313L520,313L520,314L519,315L518,316L518,316L518,317L517,318L517,319L517,319L516,320L516,321L516,324L516,327Z",505,312],"EG":["M537,161L534,161L532,161L530,161L527,161L525,161L523,161L520,161L518,161L516,161L513,161L511,161L509,161L506,161L504,161L502,161L499,161L498,161L498,160L499,160L498,159L498,159L498,159L497,161L497,161L496,161L493,161L490,161L488,161L485,161L482,161L479,161L477,161L474,161L471,161L469,161L466,161L463,161L460,161L458,161L455,161L452,161L452,159L452,157L452,156L452,154L452,152L452,150L452,149L452,147L452,145L452,144L452,142L452,140L452,138L452,136L452,135L452,133L452,131L452,129L452,128L452,126L452,124L452,122L452,120L452,119L452,117L452,115L452,113L452,111L452,110L452,108L452,106L452,104L452,104L452,103L451,101L451,99L451,98L450,96L450,96L450,95L452,94L452,93L452,92L452,91L452,90L452,89L451,88L451,86L452,86L453,85L453,85L453,84L453,84L454,85L455,85L459,84L463,85L465,85L468,86L470,87L471,88L473,88L473,88L477,89L479,90L481,90L481,91L482,91L483,90L484,90L485,89L487,87L488,87L489,87L490,87L490,87L490,86L490,86L491,85L492,85L494,85L494,85L492,86L493,86L494,86L495,85L495,85L495,84L496,84L496,84L499,85L499,85L501,85L501,85L502,85L503,86L503,86L501,85L501,86L501,87L501,87L502,87L503,88L503,88L504,88L504,88L504,87L504,87L504,87L504,87L506,88L506,89L507,89L508,88L509,88L510,88L510,88L511,89L512,88L514,88L516,88L518,87L518,87L518,87L518,87L519,89L519,91L520,93L520,93L520,94L521,96L522,98L522,99L523,101L523,102L522,102L522,103L521,108L520,111L519,113L519,114L519,115L518,116L517,115L515,113L513,112L512,111L511,109L511,108L511,107L510,106L510,105L508,103L508,102L508,102L507,101L507,99L506,98L506,98L506,99L505,100L505,101L505,101L506,103L506,103L507,104L507,106L507,106L508,107L508,108L508,109L509,109L509,110L511,112L512,113L513,114L513,115L513,116L513,117L514,118L514,119L515,120L515,120L516,121L516,125L517,125L519,130L520,132L521,134L522,136L525,142L526,143L527,144L528,145L529,146L528,146L528,146L527,146L527,147L527,147L527,150L527,151L528,154L529,154L530,155L530,155L532,156L534,158L536,160L537,161Z",487,125],"TZ":["M555,365L556,367L556,367L556,367L555,367L555,367L555,366L555,367L554,366L554,366L553,365L553,365L553,363L554,363L554,362L554,363L555,364L555,365L555,365ZM558,356L558,357L558,357L558,358L558,359L558,360L557,360L557,360L557,360L557,359L557,358L557,356L557,356ZM509,388L508,388L508,388L506,387L506,387L505,387L504,386L504,386L503,386L502,386L502,386L502,386L502,385L501,385L501,385L500,385L500,385L500,385L499,385L499,384L499,383L498,383L498,383L496,383L495,383L495,382L494,382L494,381L493,380L493,380L493,379L493,378L492,377L491,376L491,374L491,374L490,373L489,371L489,371L489,371L488,370L487,369L486,368L485,367L485,366L484,365L484,364L484,364L485,362L485,362L485,361L485,360L484,360L484,359L484,358L483,357L483,356L483,356L483,354L484,353L484,353L486,353L486,353L488,352L489,350L489,350L490,349L490,348L491,348L491,347L491,347L492,346L492,346L492,345L492,345L492,345L493,345L494,345L494,344L494,343L494,343L494,343L493,342L493,342L492,342L492,342L491,342L491,342L491,341L491,341L491,341L491,340L491,340L491,340L491,340L492,338L492,338L492,338L493,338L493,338L493,338L494,338L494,338L494,337L494,336L494,336L494,335L494,334L494,333L494,332L493,332L493,331L492,331L492,330L491,329L491,329L492,329L492,329L492,329L493,329L493,328L494,328L494,328L494,328L495,328L496,328L497,328L498,328L500,328L501,328L502,328L504,328L505,328L506,328L507,328L509,328L510,328L511,328L512,328L514,328L515,328L516,328L516,328L517,329L517,329L519,330L520,331L522,331L523,332L525,333L526,334L528,335L529,336L531,337L532,337L534,338L535,339L537,340L539,341L540,342L542,342L542,343L542,343L543,344L543,344L543,345L542,345L542,346L542,346L542,346L542,346L543,346L543,347L543,347L543,347L544,348L545,349L546,349L547,350L548,351L549,352L551,353L552,353L553,354L553,355L553,355L553,355L553,357L553,357L553,358L552,358L552,361L551,361L551,363L551,364L551,365L551,366L552,367L552,368L553,368L554,369L554,370L555,370L556,371L556,372L555,373L554,374L554,375L554,377L554,376L555,377L555,378L554,380L554,381L554,381L555,383L555,384L555,385L555,385L556,387L556,388L557,390L557,391L557,392L557,392L557,393L558,393L559,393L559,394L560,394L560,394L561,394L562,395L562,396L562,396L562,396L562,397L560,398L559,399L558,399L557,400L556,400L555,400L554,401L553,401L552,401L550,402L549,402L548,403L547,402L546,402L545,402L544,402L544,402L544,403L544,403L543,404L542,405L540,405L539,405L539,405L538,404L538,404L537,404L536,404L535,405L534,405L533,405L532,405L532,404L531,404L530,403L529,403L528,404L528,404L527,404L527,404L527,404L526,404L525,404L523,404L523,404L523,403L523,403L522,402L522,402L522,402L522,402L522,402L521,401L521,401L521,401L521,400L521,400L521,399L521,398L521,398L521,397L521,396L521,396L520,396L520,395L521,395L520,394L520,393L520,393L520,392L519,391L519,391L517,389L516,389L516,389L516,390L516,390L516,390L516,390L516,390L515,390L515,390L514,390L513,390L513,390L512,390L512,389L511,389L510,389L509,388L509,388ZM557,378L557,378L556,378L556,378L557,378L557,377L558,376L558,376L558,376L558,376L558,378L557,378Z",522,366],"BF":["M281,243L279,243L279,243L278,243L278,243L278,243L276,242L274,242L273,241L272,242L272,242L272,242L272,242L271,242L271,242L271,243L270,243L270,243L270,243L270,243L269,243L268,243L268,243L267,242L266,243L264,242L263,242L263,243L261,243L259,243L257,243L255,243L255,243L255,243L254,243L254,245L254,246L254,246L254,246L255,247L255,247L255,247L255,247L255,248L255,248L255,248L255,249L255,250L255,251L255,252L255,252L255,253L255,254L255,254L255,254L255,254L254,253L254,253L254,253L253,252L253,252L253,252L252,251L252,251L251,251L251,250L249,250L248,250L247,251L246,251L245,251L244,252L244,252L243,252L243,252L242,252L242,252L241,252L240,251L240,251L239,250L239,249L239,249L238,248L238,248L237,247L236,248L236,247L235,247L236,246L236,246L236,245L236,244L236,243L236,242L236,242L237,242L237,241L237,240L237,239L237,238L237,238L237,238L237,237L237,237L237,236L238,236L238,236L239,235L241,235L241,235L242,234L242,234L242,234L243,233L243,233L243,232L243,231L243,231L243,230L245,230L245,229L244,228L244,228L244,227L244,227L245,226L245,226L246,225L247,225L247,225L249,227L250,227L250,227L251,226L251,226L251,225L251,224L252,223L252,223L253,223L253,223L254,223L254,223L254,223L254,222L254,221L255,220L256,219L257,219L257,219L260,219L260,219L261,217L261,217L262,217L263,217L263,217L264,216L266,215L267,215L267,215L268,214L269,213L270,213L271,213L271,213L272,213L272,213L273,213L275,213L276,214L276,214L276,215L276,216L276,217L276,218L277,219L277,219L277,220L277,220L278,221L278,222L279,223L280,223L280,223L280,223L281,223L281,224L281,224L282,224L282,225L283,225L283,225L283,226L282,226L282,225L282,226L282,227L282,228L282,228L282,228L284,229L285,230L286,231L287,231L287,231L288,231L289,230L289,230L289,230L290,230L290,231L290,231L290,232L290,232L290,232L290,232L289,233L289,233L289,233L290,233L290,234L291,236L292,236L291,236L291,238L291,238L289,240L288,239L286,240L286,239L285,239L285,239L285,239L285,240L284,240L284,240L284,241L283,241L283,241L283,241L283,241L283,241L282,241L282,242L282,242L282,242L282,242L282,242L281,242L281,243Z",262,233],"ZM":["M491,434L490,434L488,434L486,434L484,434L483,435L481,436L481,436L480,436L480,437L480,438L480,439L480,440L479,440L477,441L475,442L473,443L472,444L471,446L470,448L468,449L467,451L465,452L464,452L462,451L460,451L459,451L459,451L458,450L457,450L456,450L456,450L454,450L453,449L452,448L452,448L451,448L447,447L447,448L446,448L444,448L442,448L441,449L439,447L438,446L436,444L435,443L434,443L433,442L432,441L432,441L431,438L431,436L431,434L431,432L431,430L431,427L431,425L431,423L431,420L431,418L431,416L431,414L433,414L434,414L436,414L438,414L441,414L443,414L444,414L445,414L445,414L445,414L444,413L444,413L445,412L445,411L445,410L445,410L445,408L445,407L445,406L445,405L445,405L445,404L445,404L445,403L446,403L446,403L445,402L445,401L445,400L445,399L445,399L446,399L446,400L446,400L447,400L448,400L448,401L448,402L448,402L448,403L448,403L449,403L449,403L450,402L450,402L451,402L452,402L453,402L454,402L454,401L454,401L455,402L454,402L454,403L455,404L455,404L455,405L456,405L456,405L457,405L458,406L459,406L460,406L460,406L462,407L463,407L464,407L465,407L465,407L466,407L466,407L466,406L466,406L467,405L467,404L467,404L468,404L468,404L468,406L470,407L470,408L470,409L471,409L471,409L472,409L473,409L474,410L475,410L476,411L477,411L477,411L477,412L477,413L478,413L478,413L479,413L479,414L479,414L480,415L480,416L480,417L481,417L482,417L482,417L483,417L484,417L484,416L485,416L485,416L485,417L485,417L485,417L486,418L486,418L486,417L486,417L486,416L486,414L486,413L486,412L486,410L486,409L486,408L486,408L486,409L485,409L484,409L484,409L484,409L484,410L484,410L484,410L483,410L482,410L481,410L481,409L480,408L479,408L478,407L478,406L477,406L477,405L477,404L476,404L476,403L477,402L477,401L477,399L478,398L478,398L478,397L478,396L478,395L478,393L478,392L478,391L478,390L478,389L477,387L477,387L477,387L478,386L479,386L479,385L479,385L480,384L480,383L480,383L480,382L481,382L482,381L484,381L486,381L488,380L490,380L492,380L493,380L493,380L494,381L494,382L495,382L495,383L496,383L498,383L498,383L499,383L499,384L499,385L500,385L500,385L500,385L501,385L501,385L502,385L502,386L502,386L502,386L503,386L504,386L504,386L505,387L506,387L506,387L508,388L508,388L509,388L509,389L509,389L509,389L509,390L509,390L510,390L510,390L510,390L510,390L511,390L511,390L511,391L511,391L512,392L512,392L511,393L512,394L513,394L513,394L513,395L513,396L514,396L514,397L514,397L513,398L512,398L512,399L511,399L511,399L511,399L511,400L512,401L512,401L512,402L511,403L511,403L511,404L511,404L511,404L511,405L511,406L511,406L511,408L512,409L512,410L513,410L513,410L513,410L512,411L512,411L511,411L509,412L509,412L509,413L509,413L509,414L509,414L509,415L509,416L509,416L509,416L509,417L508,418L508,418L508,418L507,419L507,419L508,419L508,419L508,420L508,420L508,420L508,420L508,420L509,421L509,422L509,422L509,422L509,422L510,422L510,421L510,421L511,422L509,422L508,423L506,423L504,424L504,424L503,425L502,425L500,425L499,426L499,426L497,426L496,427L494,427L493,428L492,428L491,428L490,429L490,429L490,430L490,430L490,431L490,432L491,433Z",472,418],"SOL":["M623,241L623,243L623,245L623,247L623,250L623,251L623,253L623,254L622,255L620,257L619,259L618,261L617,263L616,264L613,264L611,264L609,264L608,264L606,263L604,262L601,261L599,261L596,260L594,259L592,259L590,258L588,257L587,257L586,256L585,255L584,255L584,254L583,254L583,253L582,251L582,251L581,250L580,250L580,249L579,248L579,248L579,247L578,246L578,246L578,245L578,245L579,244L579,244L579,243L580,243L580,243L581,241L581,240L582,239L583,240L585,242L586,244L589,246L589,246L590,247L594,247L597,245L600,244L600,244L602,244L604,244L605,244L606,244L609,243L610,242L612,241L612,241L614,242L616,242L619,240L620,240L621,240L622,241Z",603,252],"BW":["M454,450L454,450L454,451L454,451L454,452L455,452L455,452L455,453L456,454L456,455L458,456L458,457L458,457L459,458L459,459L459,459L460,462L461,463L461,463L463,464L464,466L466,466L467,467L468,467L468,468L468,468L469,469L469,470L470,470L471,470L471,470L472,470L472,471L472,472L472,472L472,473L471,474L471,474L472,475L473,476L473,477L474,478L474,478L474,478L475,478L478,479L479,479L480,480L481,480L481,480L481,480L481,481L481,481L481,482L481,482L482,482L483,482L483,483L483,483L482,483L481,484L480,485L480,485L479,486L478,486L476,486L475,487L474,488L473,489L473,490L473,490L472,490L472,490L472,491L472,491L471,491L471,491L471,492L470,492L469,492L469,493L468,493L468,493L468,493L467,494L467,495L466,495L465,499L465,499L464,500L463,501L463,502L462,502L460,502L460,503L459,503L459,503L458,504L458,506L457,507L457,508L457,510L456,510L456,511L455,511L454,511L453,511L452,511L451,511L451,511L449,511L448,511L448,511L447,510L446,510L445,510L445,510L444,509L443,508L442,508L441,507L440,507L439,507L439,507L438,507L438,508L437,508L437,510L437,510L436,512L436,513L435,514L435,514L434,515L433,516L432,517L431,518L430,518L430,518L430,518L429,519L429,519L429,520L428,519L427,519L424,520L424,519L423,519L422,520L422,519L421,519L421,517L421,516L422,515L422,515L423,514L423,514L423,513L423,513L422,512L422,511L421,509L420,507L420,506L419,505L417,503L417,503L417,503L417,501L417,499L417,497L417,495L417,492L417,490L417,488L417,486L417,483L417,482L418,482L420,482L423,482L424,482L424,481L424,480L424,477L424,474L424,471L424,468L424,464L424,461L424,458L424,455L424,454L426,454L428,453L431,453L434,452L436,452L439,451L440,451L440,451L440,452L441,453L442,454L442,455L442,455L443,455L443,455L444,453L445,453L445,453L446,452L447,452L448,451L448,451L449,452L449,452L451,450L452,450L454,450Z",444,483],"AO":["M368,354L367,354L367,355L366,355L365,356L364,357L364,357L364,357L363,357L363,357L363,358L364,358L364,360L364,362L363,362L363,362L362,362L361,362L361,362L361,361L361,361L361,360L361,359L361,358L360,357L360,357L361,356L361,356L361,355L362,355L362,355L363,354L363,354L364,354L365,353L365,353L366,353L366,353L366,353L367,354L367,354ZM445,399L445,400L445,401L445,402L446,403L446,403L445,403L445,404L445,404L445,405L445,405L445,406L445,407L445,408L445,410L445,410L445,411L445,412L444,413L444,413L445,414L445,414L445,414L444,414L443,414L441,414L438,414L436,414L434,414L433,414L431,414L431,416L431,418L431,420L431,423L431,425L431,427L431,430L431,432L431,434L431,436L431,438L432,441L432,441L433,442L434,443L435,443L436,444L438,446L439,447L441,449L439,449L436,450L433,450L431,451L429,451L427,451L427,451L426,451L425,451L423,451L422,452L421,451L420,451L420,451L418,450L416,450L414,450L412,450L411,450L410,450L409,450L409,450L408,449L407,448L406,447L406,447L406,447L405,447L403,447L401,447L400,447L398,447L395,447L392,447L389,447L387,447L384,447L381,447L379,447L377,447L376,447L374,447L374,447L374,447L374,447L373,446L372,446L371,445L370,444L370,444L369,444L368,444L368,444L367,444L366,444L366,445L365,445L364,445L363,445L362,445L361,445L361,445L360,445L359,446L358,446L358,443L359,442L359,440L359,436L358,436L358,435L359,435L359,434L360,434L360,433L360,431L362,426L363,422L364,420L364,418L366,415L367,413L368,412L370,411L371,409L372,408L373,406L373,403L373,400L373,399L372,398L372,397L372,396L371,396L371,395L369,393L369,391L369,391L368,389L368,388L368,387L367,386L367,385L367,385L368,385L368,385L367,385L367,386L370,383L370,383L370,382L370,382L370,381L368,377L366,373L366,371L364,368L363,366L362,365L362,365L362,365L363,365L364,364L366,364L367,363L368,363L368,363L369,363L370,363L370,363L372,363L373,363L374,363L375,363L376,363L377,363L379,363L380,363L382,363L384,363L386,363L389,363L391,363L391,363L392,364L393,364L393,364L393,365L393,365L394,366L393,366L393,367L394,368L394,370L395,371L395,372L395,372L395,373L396,374L396,374L397,374L397,376L398,377L399,379L400,379L400,379L401,379L402,379L403,379L403,379L404,378L405,378L406,378L407,378L407,378L409,378L409,378L411,378L412,378L412,376L412,376L413,375L413,375L413,374L413,373L413,372L414,371L416,371L417,371L418,371L420,371L421,371L421,371L421,372L421,372L421,373L421,373L423,373L425,373L428,373L429,373L430,373L430,373L430,374L430,375L429,377L430,379L430,381L430,383L430,385L430,387L430,389L430,390L431,391L432,392L432,393L433,395L433,396L433,396L433,397L433,398L433,398L433,399L432,399L433,400L433,401L433,401L433,401L433,401L434,401L435,401L435,400L436,400L437,401L439,401L439,400L441,400L441,400L442,400L443,400L444,400L445,400L445,400L445,399Z",399,410],"DZ":["M336,38L336,39L336,39L335,40L335,40L334,41L333,42L333,42L333,42L334,43L334,43L334,43L334,45L334,46L333,48L333,48L334,49L334,50L334,50L334,52L334,53L334,54L334,55L334,55L333,57L333,58L333,58L332,59L332,60L331,60L330,60L330,62L328,63L328,63L328,64L328,65L328,66L329,68L329,69L330,70L330,70L331,71L332,72L332,72L333,73L334,75L334,76L335,77L336,78L338,79L339,80L339,80L339,82L340,84L340,86L341,88L341,91L342,92L342,94L342,96L342,96L341,97L341,98L343,99L343,100L343,101L344,103L344,104L344,105L345,106L344,109L345,113L345,115L345,117L344,119L344,120L344,121L345,122L345,123L345,125L345,125L344,126L342,127L342,128L342,129L342,129L343,131L344,133L346,135L346,136L346,137L347,139L347,140L348,141L348,141L349,142L349,142L351,141L354,142L356,143L357,143L357,144L358,146L359,148L360,149L356,151L352,154L349,156L345,159L341,161L338,163L334,166L330,168L328,169L326,171L324,173L323,174L321,176L319,177L318,178L316,180L316,180L313,181L310,181L308,182L306,182L305,183L302,183L301,183L299,184L299,184L299,184L298,184L298,184L297,183L297,183L297,182L297,182L297,182L297,181L298,181L298,181L298,181L298,180L297,179L297,178L297,178L297,178L297,177L296,177L295,176L295,176L294,176L292,176L292,176L291,174L290,174L288,174L288,174L287,174L287,173L286,173L286,172L286,172L284,171L283,170L283,170L283,169L283,169L283,168L283,168L282,167L279,165L277,164L275,162L272,160L270,159L268,157L265,155L263,154L261,152L258,151L256,149L254,147L252,146L249,144L247,142L245,141L243,139L240,138L239,137L237,135L235,134L234,134L233,133L232,132L230,131L229,130L228,129L226,128L225,127L224,127L222,126L221,125L220,124L218,123L217,122L216,121L214,120L213,119L213,118L213,116L213,115L213,113L213,111L213,110L213,109L213,108L213,108L214,108L215,107L215,106L216,106L218,105L218,104L220,103L220,103L221,102L222,102L222,102L223,101L224,101L224,101L224,101L226,101L227,101L227,101L228,101L228,101L228,100L228,100L228,99L228,99L229,99L229,99L229,99L230,99L231,99L232,99L234,99L235,98L236,98L237,97L238,96L239,95L239,94L241,93L242,93L242,92L244,92L245,91L246,90L247,90L248,90L249,90L249,89L249,89L249,88L248,88L248,88L248,88L247,88L247,87L248,87L248,86L248,86L247,85L247,85L247,84L247,84L248,83L248,83L249,84L250,83L253,82L253,82L254,81L254,81L254,80L254,80L255,80L257,80L257,80L259,80L260,80L262,80L263,80L264,80L266,80L266,80L266,80L266,79L266,78L266,78L267,77L267,76L266,76L265,75L265,75L264,74L264,74L264,72L263,71L263,70L263,68L263,66L262,66L262,65L263,64L263,62L262,61L262,60L262,60L262,60L262,59L262,59L262,58L262,58L262,57L261,57L259,56L259,55L259,54L260,55L261,54L263,54L264,53L265,52L266,51L267,50L268,49L272,48L272,48L273,48L274,48L275,47L276,46L277,45L278,44L280,43L282,43L284,42L289,42L291,41L293,41L295,40L296,40L300,40L302,39L308,39L309,39L310,39L312,41L312,41L313,41L315,40L318,39L319,38L320,37L321,37L321,38L324,38L325,38L326,38L326,37L327,37L329,38L330,39L331,39L332,39Z",293,110]}''')
SANS_COMPTEUR = set(json.loads(r'''["ATLAS_SECHERESSE_ET_INONDATIONS_SENEGAL", "Africa_Climate_Intelligence_Platform", "Africa_Climate_Risk_Atlas", "African-Conservation-Human-Development-Observatory", "Atlas_Senegal_Climate_Health_Vulnerability_and_Risk", "BURUNDI_ONSET_OFFSET_LRS_ATLAS", "Burundi_Climate_Risk_and_Future_Projections_Atlas", "CAR_Climate_Risk_and_Future_Projections_Atlas", "CAR_Malaria_Risk_and_Surveillance_Atlas", "CAR_ONSET_OFFSET_LRS_ATLAS", "EWARS_PLUS_DASHBOARD_SENEGAL", "Guinea_Bisssau_Climate_Risk_and_Future_Projections_Atlas", "MALARIA_VS_RAINFALL_MAPPING_SENEGAL_2025", "Malaria_Guinea_Bissau-Dashboard", "Malaria_Guinea_Bissau_ARBOTHAI-EWS-Dashboard", "SENEGAL_ONSET_OFFSET_LRS_ATLAS", "Senegal_Climate_Risk_and_Future_Projections", "Senegal_Climate_Risk_and_Vulnerability_Atlas", "WASHINGTON_DC_MARYLAND_WEATHER_WATCH", "car-vectri-monthly-eir-dashboard", "dashboard_climate_malaria_senegal_2026", "human-development-africa", "meteorologue-id-senegal", "observatoire_3_maladies_burundi", "observatoire_3_maladies_guinee_bissau", "observatoire_3_maladies_rca", "observatoire_3_maladies_senegal", "presentation_dashboard_ccplp", "senegal-climate-vulnerability-atlas"]'''))
# identifiant du Space | nom affiché | zone (S Sénégal, G Guinée, O autres pays d'Afrique, A Afrique et régions, T autres)
CATALOGUE = r'''
africa_children_climate_risk_atlas|Atlas des risques climatiques pour les enfants d'Afrique|A
Africa_Climate_Intelligence_Platform|Plateforme d'intelligence climatique de l'Afrique|A
Africa_Climate_Risk_and_Future_Projections_Atlas|Atlas des risques climatiques et des projections futures de l'Afrique|A
Africa_Climate_Risk_Atlas|Atlas des risques climatiques|A
AFRICA_MALARIA_INTELLIGENCE_WHO_DASHBOARD|Paludisme en Afrique, données de l'OMS|A
AFRIQUE_OBSERVATOIRE_ENERGIE|L'énergie en Afrique : le tableau complet|A
AFRIQUE_ENERGIE_ACCES_ELECTRICITE|L'électricité en Afrique : accès, cuisson et sources|A
AFRIQUE_SOLAIRE_CALCULATEUR|Calculateur solaire pour l'Afrique|A
Africa_Population_Atlas|Atlas de la population de l'Afrique|A
AFRICA_VBD_CLIMATE_SUITABILITY_CORDEX|Maladies vectorielles en Afrique : aptitude climatique|A
African-Conservation-Human-Development-Observatory|Afrique : conservation et développement humain|A
AfriENSO|AfriENSO|A
ATLAS_SECHERESSE_ET_INONDATIONS_SENEGAL|Atlas des risques de sécheresse et d'inondation au Sénégal|S
Atlas_Senegal_Climate_Health_Vulnerability_and_Risk|Atlas climat-santé du Sénégal : vulnérabilité et risques|S
BENIN_BAC_ANNALES_SUJETS_CORRIGES|BAC Bénin|O
Bilan-Activites-UL|Bilan d'activités, Université de Labé|G
burundi-climate-hazards-displacement|Burundi : catastrophes naturelles et déplacements|O
Burundi_Climate_Risk_and_Future_Projections_Atlas|Atlas des risques climatiques et des projections futures du Burundi|O
BURUNDI_ONSET_OFFSET_LRS_ATLAS|Burundi : début, fin et durée de la saison des pluies|O
CAMEROON_CLIMATE_MALARIA_VECTRI_CMIP6_CSIDNET|Cameroun : climat et paludisme, VECTRI et CMIP6|O
car-health-facilities-internal-displacement|RCA : déplacements internes et offre de soins|O
car-targeted-free-healthcare-costing|RCA : coût de la gratuité ciblée des soins|O
car-vectri-monthly-eir-dashboard|RCA : transmission mensuelle du paludisme (EIR, VECTRI)|O
CAR_Climate_Risk_and_Future_Projections_Atlas|Atlas des risques climatiques et des projections futures de la RCA|O
CAR_Malaria_Risk_and_Surveillance_Atlas|RCA : observatoire climat et paludisme|O
CAR_ONSET_OFFSET_LRS_ATLAS|RCA : début, fin et durée de la saison des pluies|O
CLIMATE_MALARIA_GUINEA-BISSAU_VECTRI_MODELING|Guinée-Bissau : climat et paludisme, modèle VECTRI|O
CLIMATE_MALARIA_GUINEA_NGAYO_MODELING|Guinée : climat et paludisme, modèle NGAYO|G
CLIMATE_MALARIA_GUINEA_VECTRI_MODELING|Guinée : climat et paludisme, modèle VECTRI|G
CLIMATE_MALARIA_NIGER_VECTRI_MODELING|Niger : climat et paludisme, modèle VECTRI|O
CLIMATE_MALARIA_SENEGAL_NGAYO_MODELING|Sénégal : climat et paludisme, modèle NGAYO|S
CLIMATE_MALARIA_SENEGAL_VECTRI_MODELING|Sénégal : climat et paludisme, modèle VECTRI|S
Cote_Ivoire_VIH_Climat|Côte d'Ivoire : VIH et climat|O
Dakar_Air_Pathways_Dust_Fires|Dakar : trajectoires de l'air, poussières et feux|S
DASHBOARD_AEDES_HABITAT_SUITABILITY_AFRICA|Moustiques Aedes en Afrique : habitats favorables|A
dashboard_climate_malaria_senegal_2026|Paludisme au Sénégal, premier semestre 2026 et perspectives (version anglaise)|S
DASHBOARD_DROUGHT_FLOOD_HEAT_RISK_AFRICA|Afrique : sécheresse, inondation, chaleur|A
DASHBOARD_DROUGHT_FLOOD_HEAT_RISK_DRC|RDC : sécheresse, inondation, chaleur|O
dashboard_ews_malaria_senegal|Alerte précoce du paludisme au Sénégal|S
dengue_ews_senegal|Alerte précoce de la dengue au Sénégal|S
Diouf-Data-Science|Data Science : des données à la décision|T
DRC_Climate_Risk_and_Future_Projections_Atlas|Atlas climatique de la RDC|O
EdT-UL|Emploi du temps 2026-2027, Université de Labé|G
eLab-Capteurs-Biomedicaux|Laboratoire virtuel : capteurs biomédicaux|T
emerging_disease_atlas_africa|Atlas des maladies émergentes en Afrique|A
EWARS_PLUS_DASHBOARD_SENEGAL|Sénégal : tableau de bord EWARS Plus|S
Fire-and-Fire-Weather-Senegal-Guinea|Sénégal et Guinée : feux et météo des feux|SG
Fouta_Djallon_Water_Atlas|Atlas de l'eau du Fouta Djallon|G
FP_Senegal_Climate_Health_Financing_Dashboard|Sénégal : profil de risque climat-santé|S
Guinea-Heatwave-Intelligence|Vagues de chaleur en Guinée|G
Guinea_Bisssau_Climate_Risk_and_Future_Projections_Atlas|Atlas des risques climatiques et des projections futures de la Guinée-Bissau|O
GUINEA_ONSET_OFFSET_LRS_ATLAS|Guinée : début, fin et durée de la saison des pluies|G
GUINEE_ACCES_SANTE_DISTANCE_POPULATION_PREFECTURES|Guinée : accès aux soins par préfecture|G
GUINEE_ALERTES_EXTREMES_METEO_7_JOURS|Guinée : alertes météo extrêmes à 7 jours|G
GUINEE_BAC_CPGE_ANNALES_SUJETS_CORRIGES|BAC et CPGE Guinée|G
Guinee_Climat_Paludisme_TB_VIH|Guinée : climat, paludisme, tuberculose et VIH|G
GUINEE_TERRITOIRE_HABITE_POPULATION|Guinée : territoire habité et population|G
human-development-africa|Développement humain en Afrique, 2000-2024|A
idiouf-dashboard-meteo-italy|Météo Italie, Bellagio|T
idiouf-dashboard-meteo-senegal|Météo Sénégal|S
idiouf-dashboard-meteo-sn|Sénégal : bulletin météo et impacts|S
idiouf-dashboard-meteo-sn_rca|Météo RCA|O
ipc-car-acute-food-insecurity-2026|RCA : insécurité alimentaire aiguë (IPC)|O
joj-dakar2026-alerte-chaleur-sante|JOJ Dakar 2026 : alerte chaleur-santé|S
Malaria_Guinea_Bissau-Dashboard|Guinée-Bissau : tableau de bord paludisme|O
Malaria_Guinea_Bissau_ARBOTHAI-EWS-Dashboard|Guinée-Bissau : alerte précoce du paludisme (ARBOTHAI)|O
Malaria_Senegal_ARBOTHAI-EWS-Dashboard|Sénégal : alerte précoce du paludisme (ARBOTHAI)|S
MALARIA_VS_RAINFALL_MAPPING_SENEGAL_2025|Sénégal : paludisme et pluies 2025|S
meteo-tanzania|Météo Tanzanie, Dar es Salaam|O
meteorologue-id-rdc|Météorologue ID, bulletins de prévision de la RDC|O
meteorologue-id-senegal|Météorologue ID, bulletins de prévision du Sénégal|S
NGAYO_MALARIA_CLIMATE_MODELING_SENEGAL|NGAYO : modélisation climat-paludisme au Sénégal|S
Niger_Climate_Risk_and_Future_Projections_Atlas|Atlas des risques climatiques et des projections futures du Niger|O
NIGER_ONSET_OFFSET_LRS_ATLAS|Niger : début, fin et durée de la saison des pluies|O
NIGERIA_CLIMATE_MALARIA_VECTRI_CMIP6_CSIDNET|Nigeria : climat et paludisme, VECTRI et CMIP6|O
NIGERIA_MALARIA_VECTRI_CORDEX_DASHBOARD_CSIDNET|Nigeria : paludisme, VECTRI et CORDEX|O
observatoire-senegal-climat-meteo|Observatoire climat et météo du Sénégal|S
observatoire_3_maladies_burundi|Observatoire des trois maladies, Burundi|O
observatoire_3_maladies_guinee_bissau|Observatoire des trois maladies, Guinée-Bissau|O
observatoire_3_maladies_niger|Observatoire des trois maladies, Niger|O
observatoire_3_maladies_rca|Observatoire des trois maladies, RCA|O
observatoire_3_maladies_senegal|Observatoire des trois maladies, Sénégal|S
PaluClim-Senegal-Paludisme-Biologie-Climat|PaluClim Sénégal : paludisme, biologie et climat|S
PALUDISME_GUINEE_MODELISATION_SPATIO_TEMPORELLE_INLA_PYTHON|Guinée : modélisation spatio-temporelle du paludisme (INLA)|G
PALUDISME_SENEGAL_MODELISATION_SPATIO_TEMPORELLE_INLA_PYTHON|Sénégal : modélisation spatio-temporelle du paludisme (INLA)|S
PaluNiger-Paludisme-CPS-MILDA-Climat|PaluNiger : paludisme, CPS, MILDA et climat|O
Parcours-WSL-Python-Climat|Parcours WSL et Python pour le climat|T
presentation_dashboard_ccplp|Paludisme au Sénégal, premier semestre 2026 et perspectives|S
RDC_ACCES_SANTE_DISTANCE_POPULATION_TERRITOIRES|RDC : accès aux soins par territoire|O
RDC_TERRITOIRE_HABITE_POPULATION|RDC : territoire habité et population|O
Reussir-au-Lycee|Réussir au Lycée|S
SCHISTO-CLIM-Cameroon|SCHISTO-CLIM : schistosomiase et climat au Cameroun|O
SenAgriClim|SenAgriClim : agriculture et climat au Sénégal|S
senegal-climate-health-observatory|Observatoire climat-santé du Sénégal|S
senegal-climate-vulnerability-atlas|Atlas Sénégal : vulnérabilité climatique|S
Senegal-Heatwave-Intelligence|Vagues de chaleur au Sénégal|S
senegal-socioeconomic-observatory|Observatoire socio-économique du Sénégal|S
senegal-vectri-monthly-eir-dashboard|Sénégal : transmission mensuelle du paludisme (EIR, VECTRI)|S
SENEGAL_ACCES_SANTE_DISTANCE_POPULATION_DISTRICTS|Sénégal : accès aux soins par district|S
SENEGAL_ALERTES_EXTREMES_METEO_7_JOURS|Sénégal : alertes météo extrêmes à 7 jours|S
SENEGAL_BAC_ANNALES_OFFICIELLES_ENTRAINEMENT|BAC Sénégal|S
SENEGAL_CLIMAT_MNT_COLLOQUE_2026|Climat et MNT au Sénégal, 5e Colloque national sur les MNT|S
Senegal_Climate_Risk_and_Future_Projections|Atlas des risques climatiques et des projections futures du Sénégal|S
Senegal_Climate_Risk_and_Vulnerability_Atlas|Atlas Sénégal : risques et vulnérabilité climatiques|S
SENEGAL_DENGUE_SST_PREDICTABILITY_SPY4CAST|Sénégal : prévisibilité de la dengue par les températures de l'océan|S
SENEGAL_GUINEA_FIRE_SST_PREDICTABILITY_SPY4CAST|Sénégal et Guinée : prévisibilité des feux par les températures de l'océan|SG
SENEGAL_GUINEE_PALUDISME_CLIMAT_ALERTE|Sénégal et Guinée : paludisme, climat et alerte précoce|SG
SENEGAL_HEATWAVE_EARLY_WARNING|Alerte précoce des vagues de chaleur au Sénégal|S
SENEGAL_MALARIA_EIR_SST_PREDICTABILITY_SPY4CAST|Sénégal : prévisibilité du paludisme par les températures de l'océan|S
SENEGAL_MALARIA_FORECAST_HUB|Sénégal : comparaison des modèles de prévision du paludisme|S
SENEGAL_ONSET_OFFSET_LRS_ATLAS|Sénégal : début, fin et durée de la saison des pluies|S
SENEGAL_TERRITOIRE_HABITE_POPULATION|Sénégal : territoire habité et population|S
SENEGAL_ZONES_INONDABLES_EXPOSITION_3D|Sénégal : zones inondables et exposition|S
SeroCOVID_Dakar_dashboard|SéroCOVID Dakar|S
SoilClim_Rotations|SoilClim : sols, climat et rotations de cultures|T
Solar-PV-Climate-Risk-Senegal-Guinea|Sénégal et Guinée : énergie solaire et risque climatique|SG
Tanaff-Eau|Tanaff Eau|S
UL-Informatique-IA-L1|Informatique et IA, Licence 1, Université de Labé|G
V20-ENSO-Monitor|V20 : suivi d'El Niño et de La Niña|T
veille-agroclimatique-guinee|Veille agro-climatique de la Guinée|G
veille-agroclimatique-rdc|Veille agro-climatique de la RDC|O
veille-agroclimatique-senegal|Veille agro-climatique du Sénégal|S
WASHINGTON_DC_MARYLAND_WEATHER_WATCH|Veille météo de Washington DC et du Maryland|T
West-Africa-Heatwave-Intelligence|Vagues de chaleur en Afrique de l'Ouest|A
'''
STYLE = r'''
#stats{--c1:#0f8f84;--c2:#d99a2b;--c3:#3a7bd5;--c4:#e0644b;--c5:#8a6fd1;--c6:#8b98a6;--r:22px;padding-top:34px}
html[data-theme="dark"] #stats{--c1:#3fd0c2;--c2:#f0bd5e;--c3:#78aef5;--c4:#ff8d75;--c5:#b7a0f5;--c6:#93a3b5}
#stats *{box-sizing:border-box}
#stats a{text-decoration:none}
#stats [hidden]{display:none!important}
#stats h2{font-family:var(--serif);font-weight:700;font-size:clamp(1.65rem,3.4vw,2.4rem);line-height:1.15;letter-spacing:-.6px;margin:0 0 8px}
#stats h3{font-family:var(--serif);font-weight:700;font-size:1.2rem;line-height:1.3;margin:0 0 14px}
.q-bloc{margin:0 0 74px;scroll-margin-top:140px}
.q-tete{margin:0 0 24px;max-width:760px}
.q-tete p{margin:0;color:var(--muted);font-size:1rem;line-height:1.6}
.q-carte{background:var(--surface);border:1px solid var(--rule);border-radius:var(--r);padding:26px;min-width:0;box-shadow:var(--shadow)}
.q-note{font-size:.84rem;color:var(--muted);line-height:1.5;margin:14px 0 0}
.q-num{font-variant-numeric:tabular-nums}
/* en-tete */
.q-hero{position:relative;overflow:hidden;isolation:isolate;border-radius:30px;color:#fff;background:#071a2c;padding:46px 46px 34px;margin:0 0 22px;box-shadow:0 30px 80px -30px rgba(5,25,45,.65)}
.q-hero::before{content:"";position:absolute;inset:-30%;z-index:-2;background:radial-gradient(38% 46% at 22% 30%,rgba(18,150,138,.75),transparent 70%),radial-gradient(34% 42% at 82% 22%,rgba(58,123,213,.55),transparent 70%),radial-gradient(40% 40% at 70% 92%,rgba(217,154,43,.38),transparent 70%)}
.q-hero .q-fond{position:absolute;z-index:-1;right:-30px;top:-46px;height:122%;opacity:.13}
.q-fond path{fill:#fff}
.q-hgrid{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,.75fr);gap:34px;align-items:center}
.q-live{display:inline-flex;align-items:center;gap:9px;font-size:.8rem;font-weight:600;border:1px solid rgba(255,255,255,.24);background:rgba(255,255,255,.09);border-radius:99px;padding:4px 14px;margin:0 0 18px}
.q-live i{width:9px;height:9px;border-radius:50%;background:#ffd479}
.q-live.on i{background:#4dffb0;box-shadow:0 0 0 0 rgba(77,255,176,.7)}
#stats h1{font-family:var(--serif);font-weight:700;font-size:clamp(2.05rem,4.6vw,3.5rem);line-height:1.06;letter-spacing:-1.3px;margin:0 0 16px;color:#fff}
.q-hero p{margin:0;color:rgba(255,255,255,.82);line-height:1.6;max-width:54ch}
.q-act{display:flex;flex-wrap:wrap;gap:12px;margin-top:24px}
.q-bt{display:inline-flex;align-items:center;gap:8px;font-weight:650;font-size:.93rem;line-height:1.2;padding:13px 21px;border-radius:13px;border:1px solid transparent;transition:transform .2s,box-shadow .2s,background .2s}
.q-bt:hover{transform:translateY(-2px)}
.q-bt.p{background:#fff;color:#0a2036;box-shadow:0 10px 26px -10px rgba(0,0,0,.55)}
.q-bt.s{border-color:rgba(255,255,255,.38);color:#fff;background:rgba(255,255,255,.06)}
.q-total{text-align:right}
.q-total b{display:block;font-family:var(--serif);font-size:clamp(4.4rem,11.5vw,8.6rem);line-height:.95;letter-spacing:-4px;font-variant-numeric:tabular-nums;background:linear-gradient(180deg,#fff 30%,#9fe9dd);-webkit-background-clip:text;background-clip:text;color:transparent;padding-right:4px}
.q-total span{display:block;margin-top:10px;font-size:.95rem;color:rgba(255,255,255,.82)}
.q-kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-top:36px}
.q-kpi{border:1px solid rgba(255,255,255,.15);background:rgba(255,255,255,.075);border-radius:17px;padding:16px 18px;-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}
.q-kpi svg{width:21px;height:21px;stroke:#8ff0e2;fill:none;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;display:block;margin-bottom:9px}
.q-kpi b{display:block;font-size:1.7rem;line-height:1.15;font-weight:700;font-variant-numeric:tabular-nums}
.q-kpi span{font-size:.82rem;line-height:1.35;color:rgba(255,255,255,.78);display:block}
/* sommaire */
.q-nav{position:sticky;top:90px;z-index:20;display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding:7px;margin:0 0 54px;border:1px solid var(--rule);border-radius:17px;background:color-mix(in srgb,var(--surface) 88%,transparent);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);box-shadow:var(--shadow)}
.q-nav::-webkit-scrollbar{display:none}
.q-nav a{flex:1 0 auto;text-align:center;white-space:nowrap;font-size:.86rem;font-weight:600;color:var(--ink-soft);padding:9px 14px;border-radius:11px;line-height:1.3}
.q-nav a:hover{background:var(--paper2)}
.q-nav a.on{background:var(--navy);color:var(--surface)}
/* podium */
.q-pod{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin-bottom:18px}
.q-pc{position:relative;overflow:hidden;display:flex;flex-direction:column;color:inherit;transition:transform .25s,box-shadow .25s}
a.q-pc:hover{transform:translateY(-5px);box-shadow:var(--shadow-lg)}
.q-pc::before{content:"";position:absolute;inset:0 0 auto;height:5px;background:var(--t)}
.q-rg{font-family:var(--serif);font-size:3.3rem;line-height:1;font-weight:700;color:var(--t);opacity:.95}
.q-ph{display:flex;justify-content:space-between;align-items:center;margin-bottom:16px}
.q-pc h3{margin:0 0 4px!important;font-size:1.32rem!important}
.q-pc .v{font-size:2.3rem;font-weight:700;line-height:1.15;margin-top:auto;padding-top:14px;font-variant-numeric:tabular-nums}
.q-pc .v small{font-size:.9rem;font-weight:500;color:var(--muted)}
.q-pc p{margin:0;font-size:.86rem;color:var(--muted);line-height:1.45}
.q-ring{width:74px;height:74px;flex:none}
.q-ring circle{fill:none;stroke-width:9}
.q-ring .f{stroke:var(--paper2)}
.q-ring .a{stroke:var(--t);stroke-linecap:round;transform:rotate(-90deg);transform-origin:50% 50%}
.q-ring text{font:700 17px var(--sans);fill:var(--ink);text-anchor:middle}
/* barres */
.q-bars{display:grid;gap:14px}
.q-bars.deux{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px 34px}
.q-b{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:6px 12px;font-size:.95rem;line-height:1.35;align-items:baseline}
.q-b a{color:inherit;border-bottom:1px solid var(--rule)}
.q-b a:hover{border-color:var(--c1);color:var(--c1)}
.q-b em{font-style:normal;white-space:nowrap;font-variant-numeric:tabular-nums}
.q-b em i{font-style:normal;color:var(--muted);font-size:.82rem;display:inline-block;min-width:52px;text-align:right}
.q-b u{grid-column:1/-1;display:block;height:8px;border-radius:8px;background:var(--paper2);overflow:hidden;text-decoration:none}
.q-b u s{display:block;height:100%;min-width:4px;border-radius:8px;background:linear-gradient(90deg,color-mix(in srgb,var(--t,var(--c1)) 62%,transparent),var(--t,var(--c1)));text-decoration:none}
/* carte */
.q-monde{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,.75fr);gap:0;border-radius:28px;overflow:hidden;background:radial-gradient(70% 80% at 30% 40%,#0f3a55,#071a2c 75%);color:#fff;box-shadow:var(--shadow-lg);margin-bottom:18px}
.q-svg{padding:22px 0 18px 14px;min-width:0}
.q-svg svg{display:block;width:100%;height:auto;max-height:640px}
.q-svg .off{fill:rgba(255,255,255,.085);stroke:rgba(255,255,255,.17);stroke-width:.8}
.q-svg .on{fill:#2fd3c0;stroke:#071a2c;stroke-width:1}
.q-svg .lien{fill:none;stroke:rgba(255,212,121,.6);stroke-width:1.1}
.q-svg .pt{fill:#ffd479}
.q-svg .halo{fill:#ffd479;opacity:.22;transform-box:fill-box;transform-origin:center}
.q-svg text{font:500 18px var(--sans);fill:#fff}
.q-svg .surf{paint-order:stroke;stroke:#071a2c;stroke-width:4px}
.q-svg tspan{font-weight:700;fill:#ffd479}
.q-pays{padding:32px 32px 30px;background:rgba(255,255,255,.055);border-left:1px solid rgba(255,255,255,.1)}
.q-pays h3{color:#fff}
.q-pays .q-b em i{color:rgba(255,255,255,.62)}
.q-pays .q-b u{background:rgba(255,255,255,.12)}
.q-pays .q-b{--t:#2fd3c0}
.q-tri{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}
.q-duo{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
/* rythme */
.q-h{display:flex;align-items:flex-end;gap:5px;height:250px;padding-top:6px}
.q-h div{flex:1;min-width:0;height:100%;display:flex;flex-direction:column;justify-content:flex-end;text-align:center;font-size:.76rem;line-height:1.5}
.q-h.dense{gap:4px}.q-h.dense b{font-size:.66rem}.q-h b{white-space:nowrap;font-weight:600;font-variant-numeric:tabular-nums}
.q-h s{display:block;text-decoration:none;border-radius:7px 7px 2px 2px;background:linear-gradient(180deg,var(--c1),color-mix(in srgb,var(--c1) 45%,transparent));min-height:2px;transform-origin:bottom}
.q-h .max s{background:linear-gradient(180deg,var(--c2),color-mix(in srgb,var(--c2) 50%,transparent))}
.q-h .max b{color:var(--c2);font-weight:700}
.q-h span{color:var(--muted);border-top:1px solid var(--rule);padding-top:3px}
.q-axe{text-align:center;font-size:.82rem;color:var(--muted);margin:8px 0 0}
/* profil et anneaux */
.q-prof{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:1px;background:var(--rule);border:1px solid var(--rule);border-radius:var(--r);overflow:hidden;margin-bottom:18px;box-shadow:var(--shadow)}
.q-prof div{background:var(--surface);padding:20px 22px}
.q-prof span,.q-prof i{display:block;font-style:normal;font-size:.82rem;color:var(--muted);line-height:1.4}
.q-prof b{display:block;font-family:var(--serif);font-size:1.4rem;line-height:1.3}
.q-an{display:grid;grid-template-columns:150px minmax(0,1fr);gap:24px;align-items:center}
.q-an svg{width:150px;height:150px;display:block}
.q-an circle{fill:none;stroke-width:17}
.q-an text{text-anchor:middle;fill:var(--ink)}
.q-an .g{font:700 25px var(--sans)}
.q-an .l{font:500 10.5px var(--sans);fill:var(--muted)}
.q-leg{list-style:none;margin:0;padding:0;display:grid;gap:9px;font-size:.92rem;line-height:1.35}
.q-leg li{display:grid;grid-template-columns:12px minmax(0,1fr) auto;gap:10px;align-items:baseline}
.q-leg li::before{content:"";width:11px;height:11px;border-radius:4px;background:var(--t);align-self:center}
.q-leg b{font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap}
.q-leg b i{font-style:normal;font-weight:400;color:var(--muted);font-size:.84rem}
/* listes */
.q-out{display:flex;flex-wrap:wrap;gap:9px;margin:0 0 16px}
.q-ch{flex:1 1 100%;font:inherit;font-size:1rem;line-height:1.4;padding:13px 18px;border-radius:13px;border:1px solid var(--rule);background:var(--paper);color:var(--ink);min-width:0}
.q-ch::placeholder{color:var(--muted)}
.q-ch:focus-visible,.q-f:focus-visible,.q-plus:focus-visible,.q-bt:focus-visible,.q-nav a:focus-visible{outline:3px solid var(--c2);outline-offset:2px}
.q-f{font:inherit;font-size:.87rem;font-weight:600;line-height:1.3;padding:9px 16px;border-radius:99px;border:1px solid var(--rule);background:transparent;color:var(--ink-soft);cursor:pointer}
.q-f:hover{border-color:var(--c1)}
.q-f[aria-pressed="true"]{background:var(--navy);border-color:var(--navy);color:var(--surface)}
.q-l{width:100%;border-collapse:collapse;font-size:.95rem;line-height:1.4}
.q-l th{font-size:.78rem;color:var(--muted);font-weight:600;text-align:left;padding:8px 10px 8px 0}
.q-l td{padding:12px 10px 12px 0;border-top:1px solid var(--rule);overflow-wrap:anywhere}
.q-l td a{color:inherit;font-weight:550}
.q-l tbody tr:hover td{background:var(--paper)}
.q-l td a:hover{color:var(--c1);text-decoration:underline!important;text-underline-offset:3px}
.q-l .n{width:46px;color:var(--muted);font-variant-numeric:tabular-nums;padding-left:6px}
.q-l th:last-child,.q-l td:last-child{text-align:right;width:104px;padding-right:6px;font-weight:650;font-variant-numeric:tabular-nums}
.q-l td i{font-style:normal;font-weight:400;font-size:.82rem;color:var(--muted)}
.q-plus{display:block;margin:20px auto 0;font:inherit;font-weight:650;font-size:.93rem;padding:12px 24px;border-radius:13px;border:1px solid var(--rule);background:var(--paper);color:var(--ink);cursor:pointer}
.q-plus:hover{border-color:var(--c1);color:var(--c1)}
.q-vide{padding:22px 0;color:var(--muted);text-align:center}
.q-meth{columns:2;column-gap:44px;margin:0;padding-left:19px;font-size:.92rem;line-height:1.6;color:var(--ink-soft)}
.q-meth li{break-inside:avoid;margin-bottom:10px}
/* contact */
.q-contact{position:relative;overflow:hidden;isolation:isolate;border-radius:30px;background:#071a2c;color:#fff;padding:46px;display:grid;grid-template-columns:minmax(0,1.2fr) auto;gap:30px;align-items:center;margin-bottom:26px}
.q-contact::before{content:"";position:absolute;inset:0;z-index:-1;background:radial-gradient(50% 90% at 0 100%,rgba(18,150,138,.7),transparent 70%),radial-gradient(45% 90% at 100% 0,rgba(217,154,43,.42),transparent 70%)}
.q-contact h2{color:#fff}
.q-contact p{margin:0 0 6px;color:rgba(255,255,255,.84);max-width:58ch;line-height:1.6}
.q-contact .q-act{flex-direction:column;margin:0}
.q-contact .q-bt{justify-content:center}
.q-pied{font-size:.86rem;color:var(--muted);line-height:1.8}
.q-pied a{color:inherit;border-bottom:1px solid var(--rule);margin-left:12px}
/* animations */
@media (prefers-reduced-motion:no-preference){
.q-live.on i{animation:q-p 2s infinite}
.q-hero::before{animation:q-m 18s ease-in-out infinite alternate}
.q-svg .halo{animation:q-h 2.8s ease-out infinite}
.q-js .q-r{opacity:0;transform:translateY(22px);transition:opacity .7s ease,transform .7s cubic-bezier(.2,.7,.2,1)}
.q-js .q-r.vu{opacity:1;transform:none}
.q-js .q-r:not(.vu) .q-b u s{width:0!important}
.q-b u s{transition:width 1.1s cubic-bezier(.2,.7,.2,1) .15s}
.q-js .q-r:not(.vu) .q-h s{transform:scaleY(0)}
.q-h s{transition:transform .9s cubic-bezier(.2,.7,.2,1) .1s}
@keyframes q-p{70%{box-shadow:0 0 0 11px rgba(77,255,176,0)}100%{box-shadow:0 0 0 0 rgba(77,255,176,0)}}
@keyframes q-m{to{transform:translate(4%,-3%) scale(1.08)}}
@keyframes q-h{from{transform:scale(.5);opacity:.5}to{transform:scale(1.9);opacity:0}}
}
@media (max-width:980px){.q-h.dense b{visibility:hidden}.q-h.dense .max b{visibility:visible;display:flex;justify-content:center;font-size:.85rem}.q-h.dense div:nth-child(even) span{color:transparent}.q-monde{grid-template-columns:minmax(0,1fr)}.q-pays{border-left:0;border-top:1px solid rgba(255,255,255,.1)}.q-tri{grid-template-columns:repeat(2,minmax(0,1fr))}.q-kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.q-an{grid-template-columns:128px minmax(0,1fr);gap:18px}.q-an svg{width:128px;height:128px}}
@media (max-width:720px){
#stats .wrap{padding:0 16px}#stats{padding-top:18px}
.q-hero{padding:28px 22px 22px;border-radius:24px}.q-hgrid{grid-template-columns:minmax(0,1fr);gap:22px}.q-total{text-align:left}.q-total b{letter-spacing:-2.5px}.q-hero .q-fond{right:-90px;top:60px;height:70%}
.q-kpis{gap:9px;margin-top:24px}.q-kpi{padding:13px 14px}.q-kpi b{font-size:1.4rem}
.q-nav{top:70px;margin-bottom:38px}.q-bloc{margin-bottom:54px}
.q-pod,.q-duo,.q-tri,.q-bars.deux{grid-template-columns:minmax(0,1fr)}.q-pod{gap:14px}
.q-carte{padding:20px 17px}.q-pays{padding:24px 19px}.q-svg{padding:14px 0 10px}.q-svg text{font-size:23px}
.q-h{gap:2px;height:200px}.q-h div{font-size:.62rem}.q-h span{font-size:.54rem;letter-spacing:-.3px}.q-h s{border-radius:4px 4px 1px 1px}
.q-prof{grid-template-columns:repeat(2,minmax(0,1fr))}.q-prof div{padding:15px 16px}.q-prof b{font-size:1.15rem}
.q-an{grid-template-columns:104px minmax(0,1fr);gap:15px}.q-an svg{width:104px;height:104px}.q-leg{font-size:.86rem}
.q-l{font-size:.9rem}.q-l .n{width:34px}.q-l th:last-child,.q-l td:last-child{width:76px}.q-f{padding:9px 13px}
.q-meth{columns:1}.q-contact{grid-template-columns:minmax(0,1fr);padding:30px 22px;border-radius:24px}.q-pied a{margin:0 12px 0 0}}
/* pleine largeur */
#stats .wrap,body>header .wrap,body>footer .wrap{max-width:2000px;width:100%;padding-left:clamp(10px,1.7vw,32px);padding-right:clamp(10px,1.7vw,32px)}
#stats{padding-top:20px}
.q-tete{max-width:980px}
@media (min-width:1400px){.q-hero{padding:56px 60px 40px}.q-hero p{max-width:66ch}.q-svg svg{max-height:720px}.q-contact{padding:54px 60px}#stats .q-bars.deux{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (min-width:1750px){.q-duo{grid-template-columns:repeat(4,minmax(0,1fr))}.q-an{grid-template-columns:minmax(0,1fr);justify-items:center}.q-an .q-leg{width:100%}.q-an svg{width:180px;height:180px}}
@media (max-width:720px){#stats{padding-top:10px}#stats .wrap{padding-left:10px;padding-right:10px}}
.q-bt svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linejoin:round;flex:none}
.q-bt.w{background:#1faa59;color:#fff}.q-bt.w path+path{fill:currentColor;stroke:none}
.q-bt.c{font:inherit;font-weight:650;font-size:.93rem;background:var(--paper);border-color:var(--rule);color:var(--ink);cursor:pointer}
.q-share{display:flex;flex-wrap:wrap;gap:20px 34px;align-items:center;justify-content:space-between;background:var(--surface);border:1px solid var(--rule);border-radius:var(--r);box-shadow:var(--shadow);padding:28px 32px;margin:0 0 26px}
.q-share h2{font-size:1.6rem!important;margin:0 0 4px!important}.q-share p{margin:0;color:var(--muted)}.q-share .q-act{margin:0}
@media (max-width:720px){.q-share{padding:24px 20px}.q-share .q-act{width:100%;flex-direction:column}.q-share .q-bt{justify-content:center}}
a.tbtn.q-lg{display:inline-flex;align-items:center;justify-content:center;text-decoration:none}
a.tbtn.q-lg[aria-current]{background:var(--gold-soft);border-color:var(--gold);color:var(--gold)}
.q-moi{margin:0 0 14px;padding:14px 20px;border-radius:14px;background:#1faa59;color:#fff;font-weight:600;line-height:1.45}
@media (min-width:1041px) and (max-width:1240px){nav.main{gap:14px}nav.main a{font-size:.8rem}}
.q-mm h3{margin:10px 0 2px}.q-mm .q-mn{display:block;font-family:var(--serif);font-size:2.3rem;line-height:1.15}.q-mm p{margin:4px 0 0;color:var(--muted)}.q-ce{display:block;margin-top:4px}.q-bil{display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;align-items:center;background:var(--surface);border:1px solid var(--rule);border-radius:var(--r);box-shadow:var(--shadow);padding:18px 22px}.q-bil b{font-family:var(--serif);font-size:1.15rem}.q-bil span{display:flex;gap:9px}.q-bil .q-bt{padding:10px 17px}

.q-dir{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:40px;align-items:center}
.q-dir video{width:100%;aspect-ratio:16/9;border-radius:14px;background:#0a2036;display:block;object-fit:cover}
.q-dir h3{font-family:var(--serif);font-size:clamp(1.6rem,3vw,2.3rem);margin:8px 0 12px}
.q-dir p{max-width:56ch;color:var(--ink-soft);margin:0 0 22px}
.q-et{font-size:.8rem;font-weight:700;color:var(--c2)}
.q-dl{display:flex;flex-wrap:wrap;gap:11px}
.q-bt.n{background:var(--navy);color:var(--surface)}
.q-st{font-family:var(--serif);margin:30px 0 14px}
@media(max-width:700px){.q-dir{grid-template-columns:minmax(0,1fr);gap:22px}.q-dl .q-bt{flex:1 1 100%}}
.q-vi img{width:100%;aspect-ratio:16/9;object-fit:cover;border-radius:14px;display:block}

.q-bulle{position:fixed;left:0;top:0;z-index:200;pointer-events:none;opacity:0;visibility:hidden;max-width:min(300px,calc(100vw - 16px));background:#0a2036;color:#fff;border:1px solid rgba(255,255,255,.2);border-radius:12px;padding:10px 15px;box-shadow:0 14px 34px -12px rgba(0,0,0,.6);font-size:.9rem;line-height:1.4;transition:opacity .14s}
.q-bulle.on{opacity:1;visibility:visible}
.q-bulle b,.q-bulle span,.q-bulle i{display:block;font-style:normal}
.q-bulle b{font-size:1rem}.q-bulle span{color:#8ff0e2;font-weight:650}.q-bulle i{color:rgba(255,255,255,.8)}
.q-svg path.q-act2{stroke:var(--ink);stroke-width:2.2}
.q-h .q-act2 s,.q-b.q-act2 s{filter:brightness(1.18) saturate(1.15)}
.q-an circle{transition:opacity .18s}
.q-voile circle:not(.q-act2){opacity:.3}
.q-voile li:not(.q-act2){opacity:.55}
@media print{.q-bulle{display:none}}

.q-bt.y{background:#d90a17;color:#fff}
.q-bt .q-yt{width:27px;height:19px;stroke:none}.q-yt rect{fill:#fff}.q-yt path{fill:#d90a17}
.q-ytb{margin-top:0}
'''
SCRIPT = r'''
document.getElementById('yr').textContent=new Date().getFullYear();
(function(){
  var D=document,nav=D.getElementById('nav'),t=D.getElementById('theme'),s=null,EN=document.documentElement.lang==='en',calme=matchMedia('(prefers-reduced-motion:reduce)').matches;
  D.getElementById('burger').addEventListener('click',function(){nav.classList.toggle('open')});
  function th(v){D.documentElement.setAttribute('data-theme',v);t.textContent=v==='dark'?'\u2600':'\u263e';try{localStorage.setItem('idd_theme',v)}catch(x){}}
  try{s=localStorage.getItem('idd_theme')}catch(x){}
  th(s||'light');
  t.addEventListener('click',function(){th(D.documentElement.getAttribute('data-theme')==='dark'?'light':'dark')});
  D.querySelectorAll('.q-lg').forEach(function(a){a.addEventListener('click',function(){try{localStorage.setItem('idd_lang',a.dataset.lang)}catch(x){}})});
  var mo=location.search.match(/[?&]moi=([01])/),mb=D.getElementById('moi');
  if(mo&&mb){mb.hidden=false;mb.textContent=mo[1]==='1'?(EN?'Done: your visits to this website are no longer counted on this device.':'C\'est fait : vos visites sur ce site ne sont plus comptées depuis cet appareil.'):(EN?'Your visits are counted again on this device.':'Vos visites sont de nouveau comptées depuis cet appareil.')}
  var el=D.getElementById('total'),aff=0,cours=0;
  function ecrit(n){el.textContent=n.toLocaleString(EN?'en-US':'fr-FR')}
  function va(n){
    var de=aff,t0=null,moi=++cours;aff=n;
    if(calme||D.hidden||de===n){ecrit(n);return}
    requestAnimationFrame(function pas(x){if(moi!==cours)return;t0=t0||x;var k=Math.min(1,(x-t0)/1300);ecrit(Math.round(de+(n-de)*(1-Math.pow(1-k,4))));if(k<1)requestAnimationFrame(pas)});
  }
  if(el){var garde=function(n){try{localStorage.setItem('gc_max',n+'|'+Date.now())}catch(x){}},vu=0;try{var g=(localStorage.getItem('gc_max')||'').split('|');if(Date.now()-g[1]<864e5)vu=+g[0]||0}catch(x){}
    var fixe=Math.max(+el.dataset.t,vu);va(fixe);
    var direct=function(){fetch('https://ibrahimadiouf.goatcounter.com/counter/TOTAL.json').then(function(r){return r.json()}).then(function(d){
      var n=parseInt(String(d.count).replace(/\D/g,''),10);
      if(!(n>0))return;
      if(n>=fixe){fixe=n;va(n);garde(n)}D.getElementById('etat').textContent=EN?'Live':'En direct';D.querySelector('.q-live').classList.add('on');
    }).catch(function(){})};
    direct();setInterval(function(){if(!D.hidden)direct()},120000);
  }
  D.querySelectorAll('.q-liste').forEach(function(z){
    var rows=[].slice.call(z.querySelectorAll('tbody tr')),b=z.querySelectorAll('.q-f'),c=z.querySelector('.q-ch'),p=z.querySelector('.q-plus'),v=z.querySelector('.q-vide'),max=15,f='',tout=false;
    function plat(x){return x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
    var txt=rows.map(function(r){return plat(r.textContent)});
    function maj(){
      var q=plat(c.value.trim()).split(/\s+/),n=0;
      rows.forEach(function(r,i){var ok=(!f||r.dataset.z.indexOf(f)>=0)&&q.every(function(m){return txt[i].indexOf(m)>=0});if(ok)n++;r.hidden=!ok||(!tout&&n>max)});
      p.hidden=n<=max;p.textContent=tout?(EN?'Show less':'Afficher moins'):(EN?'Show all':'Afficher tout');v.hidden=n>0;
    }
    b.forEach(function(o){o.addEventListener('click',function(){f=o.dataset.z;b.forEach(function(q){q.setAttribute('aria-pressed',String(q===o))});maj()})});
    c.addEventListener('input',maj);
    p.addEventListener('click',function(){tout=!tout;maj();if(!tout)z.scrollIntoView({block:'start'})});
    maj();
  });
  var cp=D.getElementById('copier');
  if(cp)cp.addEventListener('click',function(){
    var u='https://ibrahimadiouf.com/'+(EN?'statistics':'statistiques'),ok=function(){cp.textContent=EN?'Link copied':'Lien copié';setTimeout(function(){cp.textContent=EN?'Copy link':'Copier le lien'},2500)};
    if(navigator.clipboard)navigator.clipboard.writeText(u).then(ok,function(){prompt(EN?'Link to copy:':'Lien à copier :',u)});else prompt(EN?'Link to copy:':'Lien à copier :',u);
  });
  var R=D.querySelectorAll('.q-r'),L=D.querySelectorAll('.q-nav a');
  if('IntersectionObserver' in window){
    D.documentElement.classList.add('q-js');
    var io=new IntersectionObserver(function(E){E.forEach(function(e){if(e.isIntersecting){e.target.classList.add('vu');io.unobserve(e.target)}})},{rootMargin:'0px 0px -40px 0px'});
    R.forEach(function(r){io.observe(r)});
    var so=new IntersectionObserver(function(E){E.forEach(function(e){if(e.isIntersecting)L.forEach(function(a){
      var on=a.getAttribute('href')==='#'+e.target.id;a.classList.toggle('on',on);
      if(on&&a.parentNode.scrollWidth>a.parentNode.clientWidth)a.parentNode.scrollTo({left:a.offsetLeft-a.parentNode.offsetLeft-30,behavior:calme?'auto':'smooth'})})})},{rootMargin:'-35% 0px -60% 0px'});
    D.querySelectorAll('.q-bloc[id]').forEach(function(x){so.observe(x)});
    addEventListener('beforeprint',function(){R.forEach(function(r){r.classList.add('vu')})});
  }
})();
// si le navigateur refuse la lecture directe, l'image mène au téléchargement
(function(){var v=document.querySelector('.q-dir video');if(v)v.addEventListener('error',function(){var a=document.createElement('a'),i=new Image();a.href=v.src;a.className='q-vi';a.setAttribute('aria-label',v.getAttribute('aria-label'));i.src=v.poster;i.alt='';a.appendChild(i);v.replaceWith(a)})})();
// étiquette au survol (souris) ou au toucher : nom, nombre et part de chaque élément des figures
(function(){
  var D=document,EN=D.documentElement.lang==='en',B=D.createElement('div'),cur=null,vus=EN?' of visits':' des visites';
  B.className='q-bulle';B.setAttribute('aria-hidden','true');D.body.appendChild(B);
  function S(r,q){return [].slice.call(r.querySelectorAll(q))}
  function T(e){return e?e.textContent.replace(/\s+/g,' ').trim():''}
  function num(x){return parseInt(String(x).replace(/\D/g,''),10)||0}
  function nb(n){return n.toLocaleString(EN?'en-US':'fr-FR')}
  function vis(n,doc){var p=EN?n!==1:n>1;return n===0&&!doc?(EN?'No visits':'Aucune visite'):nb(n)+(doc?(EN?(p?' documents opened':' document opened'):(p?' documents ouverts':' document ouvert')):(EN?(p?' visits':' visit'):(p?' visites':' visite')))}
  function pc(v){return v.toLocaleString(EN?'en-US':'fr-FR',{maximumFractionDigits:1})+(EN?'%':' %')}
  function met(e,nom,l1,l2,g){e._b=[nom,l1,l2||'',g||[e]];e.classList.add('q-sur')}
  // barres horizontales
  var part={};
  S(D,'.q-b').forEach(function(b){
    var nom=T(b.querySelector('span')),n=num(T(b.querySelector('em b'))),p=T(b.querySelector('em i')),doc=!!b.closest('#matieres'),pays=b.closest('#pays')&&!b.closest('.q-pays');
    if(b.closest('.q-pays'))part[nom.replace(/^[^A-Za-zÀ-ÿ]+/,'')]=p;
    met(b,nom,vis(n,doc),p?p+(doc?(EN?' of documents':' des documents'):pays?(EN?' of the country\'s visits':' des visites du pays'):vus):'');
  });
  // carte
  var P=S(D,'.q-svg svg path').filter(function(p){return p.querySelector('title')}),C=[];
  P.forEach(function(p){
    var ti=p.querySelector('title'),m=T(ti).match(/^(.*?)\s?:\s*([\d\s,.\u202f]+)$/);if(!m)return;ti.remove();
    var n=num(m[2]);met(p,m[1],vis(n),part[m[1]]?part[m[1]]+vus:'',[p]);C.push([m[1],p]);
  });
  S(D,'.q-svg svg text').forEach(function(x){
    var k=x.querySelector('tspan'),c=T(x).slice(0,T(x).length-T(k).length).trim().replace(/\.$/,''),r=C.filter(function(y){return y[0]===c})[0]||C.filter(function(y){return y[0].indexOf(c)===0})[0];
    if(!r)return;var y=x;
    do{y._b=r[1]._b;y.classList.add('q-sur');y=y.previousElementSibling}while(y&&/^(circle|path)$/.test(y.tagName)&&!y.querySelector('title')&&(y.tagName==='circle'||y.classList.contains('lien')));
  });
  // colonnes : jours et heures
  S(D,'.q-h').forEach(function(h){
    var d=S(h,'div[title]'),v=d.map(function(x){return num(T(x.querySelector('b')))}),tot=v.reduce(function(a,b){return a+b},0);
    d.forEach(function(x,i){var t=x.title,k=t.lastIndexOf(':');x.removeAttribute('title');x.setAttribute('aria-label',t);met(x,t.slice(0,k).trim(),vis(v[i]),v[i]&&tot&&!h.classList.contains('dense')?pc(100*v[i]/tot)+vus:'')});
  });
  // anneaux et leur légende
  S(D,'.q-an').forEach(function(z){
    var c=S(z,'svg circle'),l=S(z,'.q-leg li');if(c.length!==l.length)return;
    l.forEach(function(li,i){var p=T(li.querySelector('i')),n=num(T(li.querySelector('b')).replace(p,''));[li,c[i]].forEach(function(x){met(x,T(li.querySelector('span')),vis(n),p+vus,[li,c[i]])})});
  });
  // podium
  S(D,'.q-pc').forEach(function(a){var r=a.querySelector('.q-ring');if(r)met(r,T(a.querySelector('h3')),vis(num(T(a.querySelector('.v')))),T(r.querySelector('text')).replace('%',EN?'%':' %')+vus)});

  function cache(){if(!cur)return;cur._b[3].forEach(function(x){x.classList.remove('q-act2')});S(D,'.q-voile').forEach(function(x){x.classList.remove('q-voile')});cur=null;B.classList.remove('on')}
  function montre(e,x,y){
    if(cur!==e){cache();cur=e;B.textContent='';
      ['b','span','i'].forEach(function(t,i){if(e._b[i]){var n=D.createElement(t);n.textContent=e._b[i];B.appendChild(n)}});
      e._b[3].forEach(function(z){z.classList.add('q-act2')});var a=e.closest('.q-an');if(a)a.classList.add('q-voile');
      B.classList.add('on')}
    var w=B.offsetWidth,h=B.offsetHeight,W=D.documentElement.clientWidth,l=Math.max(8,Math.min(W-w-8,x-w/2)),t=y-h-16;
    if(t<8)t=y+22;B.style.transform='translate('+Math.round(l)+'px,'+Math.round(t)+'px)';
  }
  function suit(ev){var e=ev.target.closest&&ev.target.closest('.q-sur');if(e&&e._b)montre(e,ev.clientX,ev.clientY);else cache()}
  D.addEventListener('pointermove',function(ev){if(ev.pointerType!=='touch')suit(ev)});
  D.addEventListener('click',suit);
  D.documentElement.addEventListener('pointerleave',cache);
  addEventListener('scroll',cache,{passive:true});
})();
'''
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()


def get(url, auth=False, essais=5):
    h = {"User-Agent": "statistiques-ibrahimadiouf.com", "Content-Type": "application/json"}
    if auth:
        h["Authorization"] = "Bearer " + TOKEN
    for i in range(essais):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=40) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                sys.exit(f"GoatCounter refuse le jeton (erreur {e.code}) : vérifier le secret GOATCOUNTER_TOKEN et le droit « Read statistics ».") if auth else None
                raise
            if e.code == 404 and auth:
                print("Réponse 404 de GoatCounter :", re.sub(r"\?.*", "", url), e.read()[:200].decode("utf-8", "replace"))
                return "{}"
            if e.code != 429 and e.code < 500:
                raise
            time.sleep(3 * (i + 1))
        except (urllib.error.URLError, TimeoutError):
            time.sleep(3 * (i + 1))
    raise RuntimeError("Pas de réponse : " + url.split("?")[0])


def gc(chemin, **q):
    time.sleep(0.35)
    return json.loads(get(f"{GC}/api/v0/{chemin}?" + urllib.parse.urlencode(q), True))


def slug(n):
    return re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")


def sans_accent(t):
    return unicodedata.normalize("NFD", t).encode("ascii", "ignore").decode().lower()


def propre(t):
    return re.sub(r"\s*[\u2013\u2014]\s*", " - ", t).replace("\u2019", "'").strip()


def e(t):
    return H.escape(str(t), True).replace("&#x27;", "'")


def nb(x):
    return f"{x:,}".replace(",", " ")


def pct(v, t):
    return f"{100 * v / t:.1f}".rstrip("0").rstrip(".").replace(".", ",") if t else "0"


def pluriel(n, mot):
    return f"{nb(n)} {mot}{'s' if n > 1 else ''}"


# ---------- lecture ----------
def lire(debut=None, jusque=None):
    now = dt.datetime.now(dt.timezone.utc)
    fin = jusque or (now + dt.timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
    per = {"start": debut or DEBUT, "end": fin.strftime("%Y-%m-%dT%H:%M:%SZ")}
    hits, vus = [], set()
    for lim in (100, 50, 20):
        while True:
            q = dict(per, limit=lim)
            if vus:
                q["exclude_paths"] = ",".join(map(str, sorted(vus)))
            r = gc("stats/hits", **q)
            lot = [x for x in r.get("hits") or [] if x["path_id"] not in vus]
            print("Pages lues :", len(lot), "suite :", r.get("more"))
            hits += lot
            vus |= {x["path_id"] for x in lot}
            if not r.get("more") or not lot:
                break
        if hits:
            break
    if not hits:
        sys.exit("GoatCounter n'a renvoyé aucune page : page laissée telle quelle.")
    tz = "America/New_York"
    try:
        m = re.search(r'"timezone":\s*"([^"]+)"', json.dumps(gc("me")))
        if m:
            tz = m[1].split(".")[-1]
        dec = ZoneInfo(tz).utcoffset(now)
    except Exception:
        dec = ZoneInfo("America/New_York").utcoffset(now)
    jours, heures = collections.Counter(), collections.Counter()
    tout = gc("stats/total", **per)
    print("Total GoatCounter :", tout.get("total"), "- somme des pages :", sum(x["count"] for x in hits))
    for d in tout.get("stats") or []:
        base = dt.datetime.fromisoformat(d["day"][:10])
        for h, n in enumerate(d.get("hourly") or []):
            if n:
                u = base + dt.timedelta(hours=h) - dec
                jours[u.date()] += n
                heures[u.hour] += n
    det = {}
    for s in ("locations", "languages", "sizes", "browsers", "systems", "toprefs"):
        det[s], off = [], 0
        while True:
            r = gc("stats/" + s, **per, limit=100, offset=off)
            lot = r.get("stats") or []
            det[s] += lot
            off += len(lot)
            if s == "sizes" or not r.get("more") or not lot:
                break
    det["regions"] = {}
    for x in sorted(det["locations"], key=lambda x: -x["count"])[:6]:
        if x["count"] >= 5 and re.fullmatch("[A-Z]{2}", x.get("id") or ""):
            try:
                det["regions"][x["id"]] = gc("stats/locations/" + x["id"], **per, limit=100).get("stats") or []
            except Exception as err:
                print("Régions indisponibles pour", x["id"], err)
    return now, hits, jours, heures, det


def catalogue(ancienne):
    cat = {}
    for l in CATALOGUE.strip().split("\n"):
        i, t, z = l.split("|")
        cat[i] = [t, z]
    # un Space noté « non mesuré » dans la page précédente le reste tant que le compteur n'y est pas vu
    avant = {m[1]: "non mesuré" in m[2] for m in re.finditer(r'spaces/idiouf/([^"]+)" target="_blank" rel="noopener">[^<]*</a></td><td>(.*?)</td>', ancienne)}
    try:
        S = {s["id"].split("/")[1]: s for s in json.loads(get(HFAPI + "/api/spaces?author=idiouf&limit=1000&full=true")) if not s.get("private")}
    except Exception as x:
        print("Hugging Face indisponible, catalogue précédent conservé :", x)
        S = {}
    if S:
        cat = {i: v for i, v in cat.items() if i in S}
        for i, s in S.items():
            if i not in cat and i not in IGNORES:
                t = propre((s.get("cardData") or {}).get("title") or i.replace("_", " "))
                n = sans_accent(i + " " + t)
                z = ("S" if "senegal" in n or "dakar" in n else "") + ("G" if re.search(r"guine(e|a)(?![- _]biss)", n) else "")
                cat[i] = [t, z or ("A" if "afri" in n else "T")]
    sans = set()
    for i in cat:
        if avant.get(i, i in SANS_COMPTEUR or (i not in avant and i not in CATALOGUE)):
            sans.add(i)
    for i in sorted(sans):
        fs = [f["rfilename"] for f in (S.get(i) or {}).get("siblings", [])]
        for f in [f for f in ("index.html", "app.py", "src/streamlit_app.py") if f in fs]:
            try:
                if "goatcounter" in get(f"{HFAPI}/spaces/idiouf/{i}/resolve/main/{f}", essais=2):
                    sans.discard(i)
                    break
            except Exception:
                pass
    return cat, sans


# ---------- mise en page ----------
def barres(rows, coul):
    rows = [r for r in rows if r[1]]
    t, m = sum(r[1] for r in rows), max([r[1] for r in rows] or [1])
    return '<div class="stb">' + "".join(
        f'<div class="str"><span>{n if brut else e(n)}</span><span class="stv"><b>{nb(v)}</b> <i>{pct(v, t)} %</i></span>'
        f'<div class="stt"><div style="width:{100 * v / m:.1f}%;background:{coul}"></div></div></div>'
        for n, v, brut in [(*r, False)[:3] if len(r) == 2 else r for r in rows]) + "</div>"


def colonnes(vals, libelles, titres, aria):
    m = max(vals or [1]) or 1
    return f'<div class="sthh" role="img" aria-label="{e(aria)}">' + "".join(
        f'<div class="sth" title="{e(t)}"><b>{nb(v)}</b><div style="height:{170 * v / m:.0f}px"></div><span>{e(l)}</span></div>'
        for v, l, t in zip(vals, libelles, titres)) + "</div>"


def carte(i, h, p, c):
    return f'<div class="stc" id="{i}"><h3>{h}</h3><p class="sts">{p}</p>{c}</div>'


def boutons(aria, cle, liste):
    return f'<div class="stf" role="group" aria-label="{aria}">' + "".join(
        f'<button type="button" class="tbtn" data-{cle}="{k}" aria-pressed="{"false" if n else "true"}">{t}</button>'
        for n, (k, t) in enumerate(liste)) + "</div>"


def construire(now, hits, jours, heures, det, cat, sans):
    par_slug = {"/hf/" + slug(i): i for i in cat}
    # plateformes regroupées : pages du site, Space et documents ouverts
    BAC = {"G": "GUINEE_BAC_CPGE_ANNALES_SUJETS_CORRIGES", "S": "SENEGAL_BAC_ANNALES_OFFICIELLES_ENTRAINEMENT", "B": "BENIN_BAC_ANNALES_SUJETS_CORRIGES"}
    P, site, lignes, mat = collections.defaultdict(lambda: [0, 0, 0]), 0, [], collections.Counter()
    for h in hits:
        p, n, ev = h["path"], h["count"], bool(h.get("event"))
        if not n:
            continue
        if "african-books" in p.lower() or "livre africain" in (h.get("title") or "").lower():  # projet retiré : compté dans le total, sans ligne dans la page
            site += n
            continue
        if ev:
            m = re.match(r"BAC (Guinée|Sénégal|Bénin) - (.*)", p)
            k = {"Guinée": BAC["G"], "Sénégal": BAC["S"], "Bénin": BAC["B"]}[m[1]] if m else None
            t = propre(p)
            partage = "whatsapp" in p.lower() or "partage" in p.lower()
            x = re.match(r"([^\d.]+?)(?: LV\d)? \d{4}", m[2]) if m else None
            if not partage:
                mat[x[1] if x else "Cours et fascicules" if m else "Autres documents"] += n
            g = {"Guinée": "gn", "Sénégal": "sn"}.get(m[1], "") if m else ""
        else:
            q = p.lower()
            k = (BAC["G"] if q.startswith(("/bac_guinee", "/hf/guinee-bac")) else BAC["B"] if q.startswith(("/bac_benin", "/hf/benin-bac"))
                 else BAC["S"] if q == "/bac" or q.startswith(("/bac_senegal", "/hf/senegal-bac")) else par_slug.get(q))
            t = TITRES.get(p) or (cat[k][0] if k else propre(h.get("title") or p))
            if not k and q.startswith("/hf/"):
                k = q
            g = "page"
        if k:
            P[k][2 if ev and partage else 1 if ev else 0] += n
        else:
            site += n
        lignes.append((n, t, p if not ev and re.fullmatch(r"/[\w/-]*", p) and not p.startswith("/hf/") else "", g))
    lignes.sort(key=lambda r: (-r[0], sans_accent(r[1])))
    pt = sum(map(sum, P.values()))
    tot, docs = pt + site, sum(mat.values())
    if not tot:
        sys.exit("GoatCounter n'a renvoyé aucune visite : page laissée telle quelle.")
    vis = lambda i: sum(P[i]) if i in P else 0
    sans = {i for i in sans if not vis(i)}
    SITE = {BAC["G"]: "/bac_guinee_cpge", BAC["S"]: "/bac", BAC["B"]: "/bac_benin"}
    nom = lambda k: cat[k][0] if k in cat else (next((h.get("title") for h in hits if h["path"].lower() == k), None) or k[4:])

    top = sorted(((sum(v), nom(k), k, v) for k, v in P.items()), key=lambda r: (-r[0], sans_accent(r[1])))[:30]
    mx = top[0][0] if top else 1
    plat = ""
    for s, t, k, v in top:
        url = SITE.get(k) or (HF + k if k in cat else "")
        a = f'<a href="{e(url)}"{"" if url[0] == "/" else " target=\"_blank\" rel=\"noopener\"" }>{e(propre(t))}</a>' if url else e(propre(t))
        d = f"<small>{pluriel(v[0], 'visite')} de pages, {nb(v[1])} document{'s' if v[1] > 1 else ''} ouvert{'s' if v[1] > 1 else ''}{', ' + pluriel(v[2], 'partage') if v[2] else ''}</small>" if v[1] else ""
        plat += (f'<div class="str"><span>{a}{d}</span><span class="stv"><b>{nb(s)}</b> <i>{pct(s, tot)} %</i></span>'
                 f'<div class="stt"><div style="width:{100 * s / mx:.1f}%;background:var(--teal)"></div></div></div>')

    C = sorted(cat, key=lambda i: (i in sans, -vis(i), sans_accent(cat[i][0])))
    nv, ns = sum(1 for i in C if vis(i)), len(sans)
    corps = "\n".join(
        f'<tr data-z="{cat[i][1]}"><td>{n}</td><td><a href="{HF + i}" target="_blank" rel="noopener">{e(cat[i][0])}</a></td>'
        f'<td>{"<i>non mesuré</i>" if i in sans else nb(vis(i))}</td></tr>' for n, i in enumerate(C, 1))
    phrase = f"{nb(nv)} ont reçu au moins une visite, {nb(len(C) - nv - ns)} n'en ont pas encore reçu" + (f" et {nb(ns)} ne sont pas encore mesurés" if ns else "")

    # jours et heures
    d0, d1 = (min(jours), now.date()) if jours else (now.date(), now.date())
    D = [d0 + dt.timedelta(n) for n in range((d1 - d0).days + 1)][-30:]
    date = lambda d: f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]}"
    datea = lambda d: f"{date(d)} {d.year}"
    suivi = (d1 - d0).days + 1
    graph_j = carte("jours", "Visites par jour", "30 derniers jours au maximum. La journée en cours est incomplète.",
                    colonnes([jours[d] for d in D], [f"{d.day:02d}/{d.month:02d}" if len(D) <= 14 else str(d.day) for d in D],
                             [f"{datea(d)} : {pluriel(jours[d], 'visite')}" for d in D], "Visites par jour")) if suivi > 1 else ""
    hp = max(range(24), key=lambda h: heures[h])
    graph_h = carte("heures", "Visites selon l'heure de la journée", f"Cumul depuis le {datea(d0)}, heure de Dakar et de Conakry (GMT)",
                    colonnes([heures[h] for h in range(24)], range(24), [f"{h} h : {pluriel(heures[h], 'visite')}" for h in range(24)],
                             f"Visites selon l'heure, maximum à {hp} h") + '<p class="sts" style="text-align:center;margin:6px 0 0">Heure de la journée</p>')

    # répartitions
    def cumul(cle, f):
        c = collections.Counter()
        for x in det[cle]:
            c[f(x)] += x["count"]
        return c
    nm = lambda x: (x.get("name") or "").strip()
    inconnu = lambda t: not t or "unknown" in t.lower()
    pays = cumul("locations", lambda x: PAYS.get((x.get("id") or "")[:2]) or ("Inconnu" if inconnu(nm(x)) else nm(x)))
    lang = cumul("languages", lambda x: "Inconnue" if inconnu(nm(x)) else LANG.get(nm(x), nm(x)))
    tail = {"phone": "Téléphone", "tablet": "Tablette ou grand téléphone", "desktop": "Ordinateur", "desktophd": "Très grand écran d'ordinateur"}
    app = cumul("sizes", lambda x: tail.get(x.get("id") or "") or tail.get(nm(x)) or "Inconnu")
    nav = cumul("browsers", lambda x: "Inconnu" if inconnu(nm(x)) else nm(x))
    sysm = cumul("systems", lambda x: "Inconnu" if inconnu(nm(x)) else {"iOS": "iOS (iPhone, iPad)"}.get(nm(x), nm(x)))
    def source(x):
        t = nm(x)
        if inconnu(t):
            return "Accès direct ou source inconnue"
        for r, s in ((r"whatsapp|wa\.me", "WhatsApp"), (r"hf\.space|huggingface", "Hugging Face"), (r"youtu", "YouTube"), (r"linkedin|lnkd", "LinkedIn"), (r"facebook|fb\.", "Facebook"),
                     (r"chatgpt|openai", "ChatGPT"), (r"google", "Google"), (r"bing", "Bing"), (r"claude\.ai", "Claude"), (r"instagram", "Instagram"), (r"twitter|t\.co$|x\.com$", "X (Twitter)"), (r"telegram|t\.me", "Telegram"), (r"ibrahimadiouf\.com", "Site ibrahimadiouf.com")):
            if re.search(r, t, re.I):
                return s
        return t
    src = cumul("toprefs", source)
    tri = lambda c, n=15: ([(k, v) for k, v in c.most_common(n)] + ([("Autres", sum(c.values()) - sum(v for _, v in c.most_common(n)))] if len(c) > n else []))
    srcl = tri(src)
    if tot > sum(src.values()):
        srcl.append(("Non détaillée par l'outil", tot - sum(src.values())))
    # régions
    REG = {"thies": "Thiès", "labe": "Labé", "nzerekore": "N'Zérékoré", "boke": "Boké", "kedougou": "Kédougou", "sedhiou": "Sédhiou", "saint-louis": "Saint-Louis"}
    def region(t):
        t = re.sub(r"^(Region|Région) (de |du |d'|of )?|( Region| Province| Department)$", "", t.replace("\u2019", "'")).strip()
        return REG.get(sans_accent(t), t)
    drapeau = lambda c: "".join(chr(127397 + ord(x)) for x in c)
    regs = ""
    for c, L in det.get("regions", {}).items():
        if c not in CARTE:
            continue
        k = collections.Counter()
        for x in L:
            k["Région inconnue" if inconnu(nm(x)) else region(nm(x))] += x["count"]
        if len([n for n in k if n != "Région inconnue"]):
            regs += f'<div class="stc"><h3>{drapeau(c)} {e(PAYS.get(c, c))}</h3><p class="sts">Région de connexion</p>{barres(tri(k, 14), "var(--navy)")}</div>'
    # carte d'Afrique
    iso = collections.Counter()
    for x in det["locations"]:
        iso[(x.get("id") or "")[:2]] += x["count"]
    mxp = max([iso[c] for c in CARTE] or [1]) or 1
    formes = "".join(f'<path d="{d}" class="{"on" if iso[c] else "off"}"{f" style=\"fill-opacity:{0.35 + 0.65 * (iso[c] / mxp) ** 0.5:.2f}\"" if iso[c] else ""}>{f"<title>{e(PAYS[c])} : {pluriel(iso[c], 'visite')}</title>" if iso[c] else ""}</path>' for c, (d, _, _) in CARTE.items())
    vus = [c for c in CARTE if iso[c]]
    ouest = sorted([c for c in vus if CARTE[c][1] < 352], key=lambda c: (CARTE[c][2], CARTE[c][1]))
    # seuls les principaux pays sont nommés sur la carte, tous sont dans la liste
    ouest = [c for c in ouest if c in sorted(ouest, key=lambda c: -iso[c])[:8]]
    pas = min(30, 400 / max(1, len(ouest)))
    y0 = 235 if len(ouest) * pas < 330 else 160
    etiq = ""
    for n, c in enumerate(ouest):
        x, y, ye = CARTE[c][1], CARTE[c][2], y0 + n * pas
        etiq += f'<path class="lien" d="M{x} {y}L{146} {ye - 5:.0f}"/><circle cx="{x}" cy="{y}" r="3"/><text x="140" y="{ye:.0f}" text-anchor="end">{e({"CF": "RCA"}.get(c, PAYS[c]))} <tspan>{nb(iso[c])}</tspan></text>'
    for c in sorted([c for c in vus if CARTE[c][1] >= 352], key=lambda c: -iso[c])[:5]:
            etiq += f'<text x="{CARTE[c][1]}" y="{CARTE[c][2] + 5}" text-anchor="middle">{e({"CF": "RCA"}.get(c, PAYS[c]))} <tspan>{nb(iso[c])}</tspan></text>'
    hors = [(PAYS.get(c, "Inconnu"), n) for c, n in iso.most_common() if n and c not in CARTE]
    carte_af = (f'<svg class="staf" viewBox="-50 0 700 620" role="img" aria-label="Carte des visites en Afrique : {e(", ".join(f"{PAYS[c]} {iso[c]}" for c in sorted(vus, key=lambda c: -iso[c])))}">{formes}{etiq}</svg>'
                + (f'<p class="sts" style="margin:10px 0 0">Hors d\'Afrique : {e(", ".join(f"{t} {nb(n)}" for t, n in hors[:12]))}.</p>' if hors else ""))
    part = lambda c, *k: round(100 * sum(c[x] for x in k) / (sum(c.values()) or 1))
    liste = "\n".join(f'<tr data-g="{g}"><td>{f"<a href=\"{e(a)}\">{e(t)}</a>" if a else e(t)}</td><td>{nb(n)}</td></tr>' for n, t, a, g in lignes)

    connu = lambda c: next(((k, v) for k, v in c.most_common() if k not in ("Inconnu", "Inconnue")), ("-", 0))
    pc = lambda c: f"{round(100 * connu(c)[1] / (sum(c.values()) or 1))} %"
    jr = max(jours, key=lambda d: jours[d]) if jours else now.date()
    faits = "".join(f'<li><span>{a}</span><b>{e(b)}</b><i>{c}</i></li>' for a, b, c in [
        ("Pays", connu(pays)[0], pc(pays)), ("Appareil", connu(app)[0], pc(app)), ("Système", connu(sysm)[0], pc(sysm)),
        ("Navigateur", connu(nav)[0], pc(nav)), ("Langue", connu(lang)[0], pc(lang)), ("Heure de pointe", f"{hp} h - {hp + 1} h", "GMT")]
        + ([("Jour record", date(jr), pluriel(jours[jr], "visite"))] if suivi > 1 else []))
    maj = f"{datea(now.date())} à {now.hour} h {now.minute:02d}"
    # ---------- composants ----------
    COUL = ["var(--c1)", "var(--c2)", "var(--c3)", "var(--c4)", "var(--c5)", "var(--c6)"]

    def bar(nom_html, v, t, m, coul="", detail=""):
        st = f' style="--t:{coul}"' if coul else ""
        return f'<div class="q-b"{st}><span>{nom_html}</span><em><b>{nb(v)}</b> <i>{pct(v, t)} %</i></em><u><s style="width:{100 * v / m:.1f}%"></s></u></div>'

    def bars(rows, coul="", deux=False):
        rows = [r for r in rows if r[1]]
        t, m = sum(v for _, v in rows) or 1, max([v for _, v in rows] or [1])
        return f'<div class="q-bars{" deux" if deux else ""}">' + "".join(bar(e(n), v, t, m, coul) for n, v in rows) + "</div>"

    def anneau(titre, c, unite):
        rows = tri(collections.Counter({k: v for k, v in c.items() if v}), 5)
        t, r, dep, arcs = sum(v for _, v in rows) or 1, 52, 0, ""
        per = 2 * 3.14159265 * r
        for n, (k, v) in enumerate(rows):
            L = per * v / t
            arcs += f'<circle cx="70" cy="70" r="{r}" stroke="{COUL[n]}" stroke-dasharray="{max(L - 2, 1.2):.2f} {per:.2f}" stroke-dashoffset="{-dep:.2f}" transform="rotate(-90 70 70)"/>'
            dep += L
        leg = "".join(f'<li style="--t:{COUL[n]}"><span>{e(k)}</span><b>{nb(v)} <i>{pct(v, t)} %</i></b></li>' for n, (k, v) in enumerate(rows))
        g = f"{round(100 * rows[0][1] / t)} %" if rows else "-"
        return (f'<div class="q-carte q-r"><h3>{titre}</h3><div class="q-an"><svg viewBox="0 0 140 140" role="img" aria-label="{e(titre)} : {e(", ".join(f"{k} {pct(v, t)} %" for k, v in rows))}">{arcs}'
                f'<text class="g" x="70" y="73">{g}</text><text class="l" x="70" y="90">{e(unite)}</text></svg><ul class="q-leg">{leg}</ul></div></div>')

    def colonnes2(vals, lib, tit, aria):
        m = max(vals or [1]) or 1
        return f'<div class="q-h{" dense" if m > 99 or len(vals) > 24 else ""}" role="img" aria-label="{e(aria)}">' + "".join(
            f'<div{" class=\"max\"" if v == m else ""} title="{e(x)}"><b>{nb(v)}</b><s style="height:{76 * v / m:.1f}%"></s><span>{e(l)}</span></div>' for v, l, x in zip(vals, lib, tit)) + "</div>"

    def lien(k, t, cl="", corps=None):
        url = SITE.get(k) or (HF + k if k in cat else "")
        c = f' class="{cl}"' if cl else ""
        ext = "" if not url or url[0] == "/" else ' target="_blank" rel="noopener"'
        return f'<a{c} href="{e(url)}"{ext}>{corps or e(propre(t))}</a>' if url else (f'<div{c}>{corps}</div>' if corps else e(propre(t)))

    icone = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true">{d}</svg>'
    tete = lambda t, p: f'<div class="q-tete q-r"><h2>{t}</h2><p>{p}</p></div>'

    # podium
    pod = ""
    for n, (s, t, k, v) in enumerate(top[:3]):
        L = 2 * 3.14159265 * 32
        d = f"{nb(v[1])} document{'s' if v[1] > 1 else ''} ouvert{'s' if v[1] > 1 else ''}" if v[1] else "Pages et leçons consultées"
        corps_p = (f'<div class="q-ph"><span class="q-rg">{n + 1}</span><svg class="q-ring" viewBox="0 0 80 80" aria-hidden="true"><circle class="f" cx="40" cy="40" r="32"/>'
                   f'<circle class="a" cx="40" cy="40" r="32" stroke-dasharray="{L * s / tot:.1f} {L:.1f}"/><text x="40" y="46">{round(100 * s / tot)}%</text></svg></div>'
                   f'<h3>{e(propre(t))}</h3><p>{d}</p><div class="v">{nb(s)} <small>visites</small></div>')
        pod += lien(k, t, "q-carte q-pc q-r", corps_p).replace("<a ", f'<a style="--t:{COUL[n]}" ', 1).replace("<div ", f'<div style="--t:{COUL[n]}" ', 1 if not (SITE.get(k) or k in cat) else 0)
    suite = [r for r in top[3:]]
    autres = f'<div class="q-carte q-r"><h3>Ensuite</h3><div class="q-bars deux">' + "".join(
        bar(lien(k, t), s, tot, max(r[0] for r in suite)) for s, t, k, v in suite) + "</div></div>" if suite else ""

    # carte
    mxp = max([iso[c] for c in CARTE] or [1]) or 1
    fo = "".join(f'<path d="{d}" class="on" style="fill-opacity:{0.3 + 0.7 * (iso[c] / mxp) ** 0.5:.2f}"><title>{e(PAYS[c])} : {nb(iso[c])}</title></path>' if iso[c] else f'<path d="{d}" class="off"><title>{e(PAYS["SO" if c == "SOL" else c])} : {nb(iso["SO"]) if c == "SOL" else 0}</title></path>' for c, (d, _, _) in CARTE.items())
    et = ""
    for n, c in enumerate(ouest):
        x, y, ye = CARTE[c][1], CARTE[c][2], y0 + n * pas
        et += (f'<path class="lien" d="M{x} {y}L146 {ye - 6:.0f}"/><circle class="halo" cx="{x}" cy="{y}" r="{7 + 9 * (iso[c] / mxp) ** 0.5:.1f}"/><circle class="pt" cx="{x}" cy="{y}" r="3.2"/>'
               f'<text x="138" y="{ye:.0f}" text-anchor="end">{e({"CF": "RCA", "CI": "Côte d'Iv.", "GW": "G.-Bissau", "BF": "Burkina"}.get(c, PAYS[c]))} <tspan>{nb(iso[c])}</tspan></text>')
    for c in sorted([c for c in vus if CARTE[c][1] >= 352], key=lambda c: -iso[c])[:5]:
        et += f'<text class="surf" x="{CARTE[c][1]}" y="{CARTE[c][2] + 5}" text-anchor="middle">{e({"CF": "RCA"}.get(c, PAYS[c]))} <tspan>{nb(iso[c])}</tspan></text>'
    fond = f'<svg class="q-fond" viewBox="150 0 500 620" aria-hidden="true">' + "".join(f'<path d="{d}"/>' for d, _, _ in CARTE.values()) + "</svg>"
    prow = [((drapeau(c) + " " + PAYS[c]) if c in PAYS else "Inconnu", n) for c, n in iso.most_common() if n]
    prow = prow[:12] + ([("Autres pays", sum(n for _, n in prow[12:]))] if len(prow) > 12 else [])
    npays = len([c for c in iso if iso[c] and c in PAYS])
    reg = ""
    for c, L in det.get("regions", {}).items():
        if c not in CARTE:
            continue
        k = collections.Counter()
        for x in L:
            k["Région inconnue" if inconnu(nm(x)) else region(nm(x))] += x["count"]
        if len([n for n in k if n != "Région inconnue"]):
            reg += f'<div class="q-carte q-r"><h3>{drapeau(c)} {e(PAYS.get(c, c))}</h3>{bars(tri(k, 14), "var(--c3)")}</div>'

    # mois par mois : chaque mois garde son chiffre, le total général continue
    MM = collections.Counter()
    for d, n in jours.items():
        MM[(d.year, d.month)] += n
    MM[(now.year, now.month)] += 0
    rm = sorted(MM, reverse=True)[:12]
    cm = ""
    for a_, m_ in rm:
        ici = (a_, m_) == (now.year, now.month)
        pj = max(d0, dt.date(a_, m_, 1))
        fj = now.date() if ici else dt.date(a_ + m_ // 12, m_ % 12 + 1, 1) - dt.timedelta(1)
        nj = max(1, (fj - pj).days + 1)
        cm += (f'<div class="q-carte q-r q-mm"><span class="q-et">{"En cours" if ici else "Mois terminé"}</span><h3>{MOIS[m_ - 1].capitalize()} {a_}</h3><b class="q-mn">{nb(MM[(a_, m_)])}</b>'
               f'<p>visites, en {nj} jour{"s" if nj > 1 else ""} de suivi</p></div>')
    gm = (f'<h3 class="q-st">Mois par mois</h3><p class="q-note" style="margin:0 0 14px">Chaque mois garde son propre chiffre. Le total général, en haut de la page, continue d\'un mois à l\'autre.</p><div class="q-tri" style="margin-bottom:18px">{cm}</div>')
    ce = f'<span class="q-ce">dont {nb(MM[(now.year, now.month)])} en {MOIS[now.month - 1]}</span>' if len(MM) > 1 else ""

    # rythme
    gj = (f'<div class="q-carte q-r" style="margin-bottom:18px"><h3>Jour par jour</h3>' + colonnes2([jours[d] for d in D], [f"{d.day:02d}/{d.month:02d}" if len(D) <= 14 else str(d.day) for d in D],
          [f"{datea(d)} : {pluriel(jours[d], 'visite')}" for d in D], "Visites par jour") + '<p class="q-axe">30 derniers jours au maximum. La journée en cours est incomplète.</p></div>') if suivi > 1 else ""
    gh = ('<div class="q-carte q-r"><h3>Heure par heure</h3>' + colonnes2([heures[h] for h in range(24)], range(24), [f"{h} h : {pluriel(heures[h], 'visite')}" for h in range(24)],
          f"Visites selon l'heure, maximum à {hp} h") + '<p class="q-axe">Heure de Dakar et de Conakry (GMT), en cumul depuis le début du suivi</p></div>')
    prof = "".join(f'<div><span>{a}</span><b>{e(b)}</b><i>{c}</i></div>' for a, b, c in [
        ("Pays", connu(pays)[0], pc(pays) + " des visites"), ("Appareil", connu(app)[0], pc(app)), ("Système", connu(sysm)[0].split(" (")[0], pc(sysm)),
        ("Navigateur", connu(nav)[0], pc(nav)), ("Langue", connu(lang)[0], pc(lang)), ("Heure de pointe", f"{hp} h - {hp + 1} h", "heure de Dakar")])

    def outil(idd, ph, fl, th, rows):
        return (f'<div class="q-carte q-liste q-r" id="{idd}"><div class="q-out"><input class="q-ch" type="search" placeholder="{ph}" aria-label="{ph}">'
                + "".join(f'<button type="button" class="q-f" data-z="{k}" aria-pressed="{"false" if n else "true"}">{t}</button>' for n, (k, t) in enumerate(fl))
                + f'</div><table class="q-l"><thead><tr>{th}</tr></thead><tbody>\n{rows}\n</tbody></table><p class="q-vide" hidden>Aucun résultat pour cette recherche.</p><button type="button" class="q-plus" hidden>Afficher tout</button></div>')
    corps2 = corps.replace(f"<td>", '<td class="n">', 0)
    corps2 = re.sub(r'(<tr data-z="[^"]*">)<td>', r'\1<td class="n">', corps)
    zone = {"page": "P", "sn": "S", "gn": "G"}
    lig = "\n".join(f'<tr data-z="{zone.get(g, "")}"><td>{f"<a href=\"{e(a)}\">{e(t)}</a>" if a else e(t)}</td><td>{nb(n)}</td></tr>' for n, t, a, g in lignes)

    WA = "https://wa.me/?text=" + urllib.parse.quote("""📊 *Plateformes et tableaux de bord du Dr Ibrahima Diouf*

Annales du BAC, paludisme, vagues de chaleur, climat et santé : *tous les outils et leurs statistiques en direct*.

👉 https://ibrahimadiouf.com/statistiques""")
    LOGOWA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3a9 9 0 0 0-7.7 13.6L3 21l4.5-1.2A9 9 0 1 0 12 3z"/><path d="M8.6 8.2c.3-.6.9-.5 1.2 0l.7 1.5c.1.4-.6 1-.5 1.3.6 1.200 1.700 2.200 2.900 2.800.4.2 1-.8 1.400-.6l1.500.7c.5.3.5.9 0 1.300-2.700 2.200-8.600-3.300-7.200-7z"/></svg>'
    YT = "https://www.youtube.com/@ibrahimadiouf680?sub_confirmation=1"
    LOGOYT = '<svg viewBox="0 0 28 20" class="q-yt" aria-hidden="true"><rect width="28" height="20" rx="5.5"/><path d="M11 5.6v8.8l7.6-4.4z"/></svg>'
    # repris par bilan.py
    DONNEES.update(region=region, tot=tot, pt=pt, docs=docs, top=top, iso=iso, pays=pays, lang=lang, app=app, nav=nav, sysm=sysm, src=src, mat=mat, lignes=lignes, jours=jours, heures=heures, nv=nv, regions=det.get("regions", {}), d0=d0, d1=d1, hp=hp)
    # bilan du mois en cours : refait à chaque mise à jour et déposé à une adresse fixe (voir statistiques.yml)
    REL = "https://github.com/scientific-hub-lab/Dr-Ibrahima-Diouf/releases/download/bilan-en-direct/bilan-visites"
    enc = dt.datetime.now(dt.timezone.utc).date() - dt.timedelta(days=1)
    FL = icone('<path d="M12 4v11M7 11l5 5 5-5M5 20h14"/>')
    direct = (f'<div class="q-carte q-dir"><video controls playsinline preload="none" poster="{REL}.jpg" src="{REL}.mp4" aria-label="Vidéo du bilan"></video>'
              f'<div><span class="q-et">Mois en cours</span><h3>{MOIS[enc.month - 1].capitalize()} {enc.year}</h3>'
              '<p>Le bilan complet en trois pages, et sa vidéo courte à partager. Ils sont refaits plusieurs fois par jour avec les derniers chiffres.</p>'
              f'<div class="q-dl"><a class="q-bt n" href="{REL}.pdf" download>{FL}Télécharger le PDF</a><a class="q-bt c" href="{REL}.mp4" download>{FL}Télécharger la vidéo</a></div></div></div>')
    bilans = ""
    for f in sorted(glob.glob("bilan-20??-??.pdf"), reverse=True)[:12]:
        a_, m_ = int(f[6:10]), int(f[11:13])
        if (a_, m_) >= (enc.year, enc.month):
            continue
        v = f[:-4] + ".mp4"
        bilans += (f'<div class="q-bil"><b>{MOIS[m_ - 1].capitalize()} {a_}</b><span><a class="q-bt c" href="/{f}" download>PDF</a>'
                   + (f'<a class="q-bt c" href="/{v}" download>Vidéo</a>' if os.path.exists(v) else "") + "</span></div>")
    bilans = (f'<div class="q-bloc" id="bilans">{tete("Bilan à télécharger", "Le résumé du mois en PDF et en vidéo, à lire, imprimer ou partager.")}{direct}'
              + (f'<h3 class="q-st">Mois précédents</h3><div class="q-tri">{bilans}</div>' if bilans else "") + "</div>\n\n")

    return f'''<main id="top" class="page">
<section id="stats">
<div class="wrap">
<p class="q-moi" id="moi" hidden></p>
<div class="q-hero">{fond}
<div class="q-hgrid"><div>
<span class="q-live"><i></i><span id="etat">Dernier relevé</span></span>
<h1>Mes plateformes et tableaux de bord, en direct</h1>
<p>Annales du BAC, paludisme, vagues de chaleur, climat et santé : qui consulte ces outils, d'où et quand.</p>
<div class="q-act"><a class="q-bt p" href="#contact">Me contacter</a><a class="q-bt w" href="{WA}" target="_blank" rel="noopener">{LOGOWA}Partager</a><a class="q-bt y" href="{YT}" target="_blank" rel="noopener">{LOGOYT}S'abonner</a><a class="q-bt s" href="#tableaux">Voir tous les tableaux de bord</a></div>
</div><div class="q-total"><b id="total" data-t="{tot}">{nb(tot)}</b><span>visites depuis le {datea(d0)}</span>{ce}</div></div>
<div class="q-kpis">
<div class="q-kpi">{icone('<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4M7 13l3-3 2 2 5-5"/>')}<b>{nb(pt)}</b><span>visites sur les plateformes et tableaux de bord</span></div>
<div class="q-kpi">{icone('<path d="M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6"/>')}<b>{nb(docs)}</b><span>documents ouverts : sujets, corrigés, cours</span></div>
<div class="q-kpi">{icone('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>')}<b>{npays}</b><span>pays, surtout le Sénégal et la Guinée ({part(pays, "Sénégal", "Guinée")} %)</span></div>
<div class="q-kpi">{icone('<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18.5h2"/>')}<b>{part(app, "Téléphone")} %</b><span>des visites se font sur téléphone</span></div>
</div></div>
<nav class="q-nav" aria-label="Sommaire de la page"><a href="#plateformes">Plateformes</a><a href="#pays">Pays</a><a href="#rythme">Rythme</a><a href="#visiteurs">Visiteurs</a><a href="#matieres">Matières</a><a href="#tableaux">Tableaux de bord</a><a href="#pages">Pages</a><a href="#bilans">Bilan PDF et vidéo</a><a href="#contact">Contact</a></nav>

<div class="q-bloc" id="plateformes">{tete("Les plus consultés", "Pages et documents ouverts réunis, en pourcentage de toutes les visites. Touchez un nom pour ouvrir la plateforme.")}
<div class="q-pod">{pod}</div>{autres}</div>

<div class="q-bloc" id="pays">{tete("D'où viennent les visiteurs", "Nombre de visites par pays. Plus la couleur est vive, plus les visites sont nombreuses.")}
<div class="q-monde q-r"><div class="q-svg"><svg viewBox="-50 0 700 620" role="img" aria-label="Carte des visites en Afrique : {e(", ".join(f"{PAYS[c]} {iso[c]}" for c in sorted(vus, key=lambda c: -iso[c])))}">{fo}{et}</svg></div>
<div class="q-pays"><h3>Tous les pays</h3>{bars(prow)}</div></div>
<div class="q-tri">{reg}</div><p class="q-note">La région est estimée d'après la connexion internet : elle peut désigner la capitale alors que le visiteur est ailleurs.</p></div>

<div class="q-bloc" id="rythme">{tete("À quel moment", "Le rythme des visites, avec le moment le plus actif en doré.")}
{gm}{gj}{gh}</div>

<div class="q-bloc" id="visiteurs">{tete("Comment ils nous trouvent", "Les réponses les plus fréquentes, puis le détail par appareil, langue et source.")}
<div class="q-prof q-r">{prof}</div>
<div class="q-duo">{anneau("Appareils", app, "des visites")}{anneau("Langues", lang, "des visites")}{anneau("Systèmes", sysm, "des visites")}{anneau("Navigateurs", nav, "des visites")}</div>
<div class="q-carte q-r" style="margin-top:18px"><h3>Par où ils arrivent</h3>{bars(srcl, "var(--c2)", True)}<p class="q-note">L'accès direct comprend les liens ouverts depuis une application qui ne transmet pas son nom.</p></div></div>

<div class="q-bloc" id="matieres">{tete("Les matières les plus demandées", "Documents ouverts sur les plateformes du BAC : sujets, corrigés, cours et fascicules.")}
<div class="q-carte q-r">{bars(tri(mat, 30), "", True)}</div></div>

<div class="q-bloc" id="tableaux">{tete("Tous mes tableaux de bord", phrase + ".")}
{outil("catalogue", "Chercher un tableau de bord : paludisme, Guinée, chaleur...", [("", "Tous"), ("S", "Sénégal"), ("G", "Guinée"), ("O", "Autres pays d'Afrique"), ("A", "Afrique et régions"), ("T", "Autres")], '<th class="n">N°</th><th>Tableau de bord</th><th>Visites</th>', corps2)}</div>

<div class="q-bloc" id="pages">{tete("Toutes les pages et tous les documents", "Du plus visité au moins visité.")}
{outil("detail", "Chercher un sujet, une matière, une année...", [("", "Tout"), ("P", "Pages"), ("S", "Documents BAC Sénégal"), ("G", "Documents BAC Guinée")], "<th>Titre</th><th>Visites</th>", lig)}</div>

{bilans}<div class="q-bloc" id="methode">{tete("Comment lire ces chiffres", "Dernière mise à jour des détails : <span id=\"maj\">" + maj + "</span> (heure de Dakar et de Conakry). Le total est lu en direct, le reste est refait plusieurs fois par jour.")}
<div class="q-carte q-r"><ul class="q-meth">
<li>Une visite correspond à une page ou à un document ouvert. Une même personne peut donc compter plusieurs fois : ce n'est pas un nombre de personnes.</li>
<li>Les visiteurs restent anonymes : l'outil ne connaît ni leur nom, ni leur numéro, ni leur adresse. Seuls des totaux sont affichés.</li>
<li>Le compteur enregistre les visites depuis le {datea(d0)}. Les visites plus anciennes ne sont pas connues.</li>
<li>Le compteur est présent sur le site et sur les tableaux de bord publics.{f" Ceux qui ne l'ont pas encore sont indiqués « non mesuré » : cela ne veut pas dire qu'ils n'ont pas de visites." if ns else ""}</li>
<li>Le pays est celui estimé par l'outil de mesure ; la langue est celle du navigateur, pas forcément celle du visiteur.</li>
<li>Les différentes adresses d'une même source sont regroupées. La ligne « Non détaillée » est la différence entre le total et les sources affichées par l'outil.</li>
<li>Par matière, seuls les sujets, corrigés et grilles sont classés. Les cours et fascicules forment une ligne à part.</li>
<li>Les pourcentages sont arrondis, leur somme peut différer légèrement de 100 %. Mesure : GoatCounter.</li>
</ul></div></div>

<div class="q-share q-r" id="partager"><div><h2>Cette page vous a plu ?</h2><p>Partagez-la avec un élève, un enseignant ou un collègue.</p></div>
<div class="q-act"><a class="q-bt w" href="{WA}" target="_blank" rel="noopener">{LOGOWA}Partager sur WhatsApp</a><button type="button" class="q-bt c" id="copier">Copier le lien</button></div></div>

<div class="q-share q-ytb q-r" id="youtube"><div><h2>Suivez ma chaîne YouTube</h2><p>Des vidéos gratuites sur le BAC, le climat et la santé. Abonnez-vous pour voir les prochaines.</p></div>
<div class="q-act"><a class="q-bt y" href="{YT}" target="_blank" rel="noopener">{LOGOYT}S'abonner sur YouTube</a></div></div>

<div class="q-contact q-r q-bloc" id="contact"><div><h2>Une question, une idée, un document manquant ?</h2><p>Élèves, enseignants, chercheurs et institutions sont les bienvenus. Écrivez-moi, je lis chaque message.</p><p><b>ibrahima23.diouf@ucad.edu.sn</b></p></div>
<div class="q-act"><a class="q-bt p" href="mailto:ibrahima23.diouf@ucad.edu.sn?subject=Message%20depuis%20vos%20plateformes">Écrire un courriel</a><a class="q-bt s" href="https://www.linkedin.com/in/dr-ibrahima-diouf-610872108/" target="_blank" rel="noopener">LinkedIn</a><a class="q-bt s" href="/contact">Page de contact</a></div></div>
<p class="q-pied">Conçu par Dr Ibrahima Diouf <a href="/">Page personnelle</a><a href="https://huggingface.co/idiouf/spaces" target="_blank" rel="noopener">Hugging Face</a><a href="https://www.linkedin.com/in/dr-ibrahima-diouf-610872108/" target="_blank" rel="noopener">LinkedIn</a></p>
</div>
</section>
</main>'''


# ---------- version anglaise : la page française est traduite segment par segment ----------
EN = dict(l.split("|") for l in r'''Mes plateformes et tableaux de bord, en direct|My platforms and dashboards, live
Annales du BAC, paludisme, vagues de chaleur, climat et santé : qui consulte ces outils, d'où et quand.|Baccalaureate exam papers, malaria, heatwaves, climate and health: who uses these tools, from where and when.
Dernier relevé|Latest reading
Me contacter|Contact me
Partager|Share
Voir tous les tableaux de bord|See all dashboards
visites sur les plateformes et tableaux de bord|visits to the platforms and dashboards
documents ouverts : sujets, corrigés, cours|documents opened: exam papers, answer keys, lessons
des visites se font sur téléphone|of visits are made on a phone
Sommaire de la page|Page contents
Plateformes|Platforms
Pays|Countries
Rythme|Timing
Visiteurs|Visitors
Matières|Subjects
Tableaux de bord|Dashboards
Pages|Pages
Contact|Contact
Les plus consultés|Most visited
Pages et documents ouverts réunis, en pourcentage de toutes les visites. Touchez un nom pour ouvrir la plateforme.|Pages and opened documents combined, as a share of all visits. Tap a name to open the platform.
Pages et leçons consultées|Pages and lessons viewed
visites|visits
Ensuite|Next
D'où viennent les visiteurs|Where visitors come from
Nombre de visites par pays. Plus la couleur est vive, plus les visites sont nombreuses.|Number of visits by country. The brighter the colour, the more visits.
Tous les pays|All countries
Autres pays|Other countries
Région inconnue|Unknown region
La région est estimée d'après la connexion internet : elle peut désigner la capitale alors que le visiteur est ailleurs.|The region is estimated from the internet connection: it may show the capital when the visitor is elsewhere.
À quel moment|When they visit
Le rythme des visites, avec le moment le plus actif en doré.|The rhythm of visits, with the busiest time in gold.
Jour par jour|Day by day
Visites par jour|Visits per day
30 derniers jours au maximum. La journée en cours est incomplète.|Last 30 days at most. The current day is incomplete.
Heure par heure|Hour by hour
Heure de Dakar et de Conakry (GMT), en cumul depuis le début du suivi|Dakar and Conakry time (GMT), cumulative since tracking began
Comment ils nous trouvent|How they find us
Les réponses les plus fréquentes, puis le détail par appareil, langue et source.|The most common answers, then the detail by device, language and source.
Appareil|Device
Système|System
Navigateur|Browser
Langue|Language
Heure de pointe|Peak hour
heure de Dakar|Dakar time
Appareils|Devices
Langues|Languages
Systèmes|Systems
Navigateurs|Browsers
des visites|of visits
Téléphone|Phone
Tablette ou grand téléphone|Tablet or large phone
Ordinateur|Computer
Très grand écran d'ordinateur|Very large computer screen
Inconnu|Unknown
Inconnue|Unknown
Autres|Others
Par où ils arrivent|How they arrive
Accès direct ou source inconnue|Direct access or unknown source
Non détaillée par l'outil|Not itemised by the tool
L'accès direct comprend les liens ouverts depuis une application qui ne transmet pas son nom.|Direct access includes links opened from an app that does not pass on its name.
Les matières les plus demandées|Most requested subjects
Documents ouverts sur les plateformes du BAC : sujets, corrigés, cours et fascicules.|Documents opened on the BAC platforms: exam papers, answer keys, lessons and workbooks.
Mathématiques|Mathematics
Cours et fascicules|Lessons and workbooks
Français|French
Philosophie|Philosophy
Histoire-Géographie|History-Geography
Histoire|History
Géographie|Geography
Biologie-Géologie|Biology-Geology
Biologie|Biology
Géologie|Geology
SVT|Life and Earth Sciences
Économie|Economics
Sciences économiques|Economics
Arabe|Arabic
Anglais|English
Espagnol|Spanish
Portugais|Portuguese
Allemand|German
Italien|Italian
Russe|Russian
Latin|Latin
Grec|Greek
Physique-Chimie|Physics-Chemistry
Physique|Physics
Chimie|Chemistry
Concours CPGE|CPGE entrance exam
Tous mes tableaux de bord|All my dashboards
Chercher un tableau de bord : paludisme, Guinée, chaleur...|Search a dashboard: malaria, Guinea, heat...
Tous|All
Autres pays d'Afrique|Other African countries
Afrique et régions|Africa and regions
N°|No.
Tableau de bord|Dashboard
Visites|Visits
non mesuré|not measured
Aucun résultat pour cette recherche.|No result for this search.
Afficher tout|Show all
Toutes les pages et tous les documents|All pages and documents
Du plus visité au moins visité.|From most to least visited. Exam papers keep their original French titles.
Chercher un sujet, une matière, une année...|Search an exam paper, a subject, a year...
Tout|All
Documents BAC Sénégal|BAC Senegal documents
Documents BAC Guinée|BAC Guinea documents
Titre|Title
Comment lire ces chiffres|How to read these figures
Dernière mise à jour des détails :|Details last updated:
(heure de Dakar et de Conakry). Le total est lu en direct, le reste est refait plusieurs fois par jour.|(Dakar and Conakry time). The total is read live; the rest is refreshed several times a day.
Une visite correspond à une page ou à un document ouvert. Une même personne peut donc compter plusieurs fois : ce n'est pas un nombre de personnes.|A visit is one page or document opened. The same person can therefore count several times: this is not a number of people.
Les visiteurs restent anonymes : l'outil ne connaît ni leur nom, ni leur numéro, ni leur adresse. Seuls des totaux sont affichés.|Visitors remain anonymous: the tool does not know their name, phone number or address. Only totals are shown.
Le compteur est présent sur le site et sur les tableaux de bord publics.|The counter is installed on the website and on the public dashboards.
Le compteur est présent sur le site et sur les tableaux de bord publics. Ceux qui ne l'ont pas encore sont indiqués « non mesuré » : cela ne veut pas dire qu'ils n'ont pas de visites.|The counter is installed on the website and on the public dashboards. Those without it yet are marked "not measured": this does not mean they have no visits.
Le pays est celui estimé par l'outil de mesure ; la langue est celle du navigateur, pas forcément celle du visiteur.|The country is estimated by the measuring tool; the language is that of the browser, not necessarily that of the visitor.
Les différentes adresses d'une même source sont regroupées. La ligne « Non détaillée » est la différence entre le total et les sources affichées par l'outil.|The different addresses of one source are grouped. The "Not itemised" line is the difference between the total and the sources shown by the tool.
Par matière, seuls les sujets, corrigés et grilles sont classés. Les cours et fascicules forment une ligne à part.|By subject, only exam papers, answer keys and marking grids are classified. Lessons and workbooks form a separate line.
Les pourcentages sont arrondis, leur somme peut différer légèrement de 100 %. Mesure : GoatCounter.|Percentages are rounded, so their sum may differ slightly from 100%. Measurement: GoatCounter.
Cette page vous a plu ?|Did you like this page?
Partagez-la avec un élève, un enseignant ou un collègue.|Share it with a student, a teacher or a colleague.
Partager sur WhatsApp|Share on WhatsApp
Copier le lien|Copy link
Une question, une idée, un document manquant ?|A question, an idea, a missing document?
Élèves, enseignants, chercheurs et institutions sont les bienvenus. Écrivez-moi, je lis chaque message.|Students, teachers, researchers and institutions are welcome. Write to me, I read every message.
Écrire un courriel|Send an email
Page de contact|Contact page
Conçu par Dr Ibrahima Diouf|Designed by Dr Ibrahima Diouf
Page personnelle|Personal website
Page d'accueil du site|Website home page
Statistiques de visites|Visit statistics
Statistiques de visites (version anglaise)|Visit statistics (English version)
Outils et tableaux de bord|Tools and dashboards
Publications|Publications
Recherche|Research
À propos|About
Parcours|Career
Impact|Impact
Galerie|Gallery
Accueil|Home
Profil|Profile
Outils|Tools
Changer le thème|Change theme
Physicien, scientifique climat & santé|Physicist, climate & health scientist
Tous droits réservés|All rights reserved
Haut de page ↑|Back to top ↑
BAC Bénin : sujets et corrigés|BAC Benin: exam papers and answer keys
BAC Guinée : sujets et corrigés|BAC Guinea: exam papers and answer keys
BAC Sénégal : sujets et corrigés|BAC Senegal: exam papers and answer keys
BAC et CPGE Guinée : sujets et corrigés|BAC and CPGE Guinea: exam papers and answer keys
BAC et CPGE Guinée (Hugging Face)|BAC and CPGE Guinea (Hugging Face)
BAC Sénégal (Hugging Face)|BAC Senegal (Hugging Face)
BAC Bénin (Hugging Face)|BAC Benin (Hugging Face)
BAC Guinée (ancienne adresse Hugging Face)|BAC Guinea (former Hugging Face address)
RCA|CAR
Côte d'Iv.|Côte d'Iv.
Burkina|Burkina
G.-Bissau|G.-Bissau
Statistiques|Statistics
Bilan à télécharger|Report to download
Le résumé du mois en PDF et en vidéo, à lire, imprimer ou partager.|The month in brief, as a PDF and a video, to read, print or share.
Bilan PDF et vidéo|PDF and video report
Vidéo du bilan|Report video
Mois en cours|Current month
Mois précédents|Previous months
Mois par mois|Month by month
En cours|In progress
Mois terminé|Complete month
Chaque mois garde son propre chiffre. Le total général, en haut de la page, continue d'un mois à l'autre.|Each month keeps its own figure. The overall total, at the top of the page, carries on from one month to the next.
Le bilan complet en trois pages, et sa vidéo courte à partager. Ils sont refaits plusieurs fois par jour avec les derniers chiffres.|The full three-page report, and its short video to share. Both are rebuilt several times a day with the latest figures.
Télécharger le PDF|Download the PDF
Télécharger la vidéo|Download the video
Le résumé de chaque mois, à lire, imprimer ou partager.|The summary of each month, to read, print or share.
PDF|PDF
Vidéo|Video
S'abonner|Subscribe
Suivez ma chaîne YouTube|Follow my YouTube channel
Des vidéos gratuites sur le BAC, le climat et la santé. Abonnez-vous pour voir les prochaines.|Free videos on the baccalaureate, climate and health, mostly in French. Subscribe to see the next ones.
S'abonner sur YouTube|Subscribe on YouTube'''.strip().split("\n"))
CAT_EN = dict(l.split("|") for l in r'''africa_children_climate_risk_atlas|Climate Risk Atlas for the Children of Africa
Africa_Climate_Intelligence_Platform|Africa Climate Intelligence Platform
Africa_Climate_Risk_and_Future_Projections_Atlas|Africa Climate Risk and Future Projections Atlas
Africa_Climate_Risk_Atlas|Climate Risk Atlas
AFRICA_MALARIA_INTELLIGENCE_WHO_DASHBOARD|Malaria in Africa, WHO data
AFRIQUE_OBSERVATOIRE_ENERGIE|Energy in Africa: the full picture
AFRIQUE_ENERGIE_ACCES_ELECTRICITE|Electricity in Africa: access, cooking and sources
AFRIQUE_SOLAIRE_CALCULATEUR|Solar calculator for Africa
Africa_Population_Atlas|Africa Population Atlas
AFRICA_VBD_CLIMATE_SUITABILITY_CORDEX|Vector-borne diseases in Africa: climate suitability
African-Conservation-Human-Development-Observatory|Africa: conservation and human development
AfriENSO|AfriENSO
ATLAS_SECHERESSE_ET_INONDATIONS_SENEGAL|Senegal Drought and Flood Risk Atlas
Atlas_Senegal_Climate_Health_Vulnerability_and_Risk|Senegal Climate-Health Atlas: vulnerability and risk
BENIN_BAC_ANNALES_SUJETS_CORRIGES|BAC Benin
Bilan-Activites-UL|Activity report, University of Labé
burundi-climate-hazards-displacement|Burundi: natural hazards and displacement
Burundi_Climate_Risk_and_Future_Projections_Atlas|Burundi Climate Risk and Future Projections Atlas
BURUNDI_ONSET_OFFSET_LRS_ATLAS|Burundi: onset, cessation and length of the rainy season
CAMEROON_CLIMATE_MALARIA_VECTRI_CMIP6_CSIDNET|Cameroon: climate and malaria, VECTRI and CMIP6
car-health-facilities-internal-displacement|CAR: internal displacement and health services
car-targeted-free-healthcare-costing|CAR: cost of targeted free healthcare
car-vectri-monthly-eir-dashboard|CAR: monthly malaria transmission (EIR, VECTRI)
CAR_Climate_Risk_and_Future_Projections_Atlas|CAR Climate Risk and Future Projections Atlas
CAR_Malaria_Risk_and_Surveillance_Atlas|CAR: climate and malaria observatory
CAR_ONSET_OFFSET_LRS_ATLAS|CAR: onset, cessation and length of the rainy season
CLIMATE_MALARIA_GUINEA-BISSAU_VECTRI_MODELING|Guinea-Bissau: climate and malaria, VECTRI model
CLIMATE_MALARIA_GUINEA_NGAYO_MODELING|Guinea: climate and malaria, NGAYO model
CLIMATE_MALARIA_GUINEA_VECTRI_MODELING|Guinea: climate and malaria, VECTRI model
CLIMATE_MALARIA_NIGER_VECTRI_MODELING|Niger: climate and malaria, VECTRI model
CLIMATE_MALARIA_SENEGAL_NGAYO_MODELING|Senegal: climate and malaria, NGAYO model
CLIMATE_MALARIA_SENEGAL_VECTRI_MODELING|Senegal: climate and malaria, VECTRI model
Cote_Ivoire_VIH_Climat|Côte d'Ivoire: HIV and climate
Dakar_Air_Pathways_Dust_Fires|Dakar: air pathways, dust and fires
DASHBOARD_AEDES_HABITAT_SUITABILITY_AFRICA|Aedes mosquitoes in Africa: habitat suitability
dashboard_climate_malaria_senegal_2026|Malaria in Senegal, first half of 2026 and outlook (English version)
DASHBOARD_DROUGHT_FLOOD_HEAT_RISK_AFRICA|Africa: drought, flood, heat
DASHBOARD_DROUGHT_FLOOD_HEAT_RISK_DRC|DRC: drought, flood, heat
dashboard_ews_malaria_senegal|Malaria early warning in Senegal
dengue_ews_senegal|Dengue early warning in Senegal
Diouf-Data-Science|Data Science: from data to decisions
DRC_Climate_Risk_and_Future_Projections_Atlas|DRC Climate Atlas
EdT-UL|2026-2027 timetable, University of Labé
eLab-Capteurs-Biomedicaux|Virtual laboratory: biomedical sensors
emerging_disease_atlas_africa|Atlas of Emerging Diseases in Africa
EWARS_PLUS_DASHBOARD_SENEGAL|Senegal: EWARS Plus dashboard
Fire-and-Fire-Weather-Senegal-Guinea|Senegal and Guinea: fires and fire weather
Fouta_Djallon_Water_Atlas|Fouta Djallon Water Atlas
FP_Senegal_Climate_Health_Financing_Dashboard|Senegal: climate-health risk profile
Guinea-Heatwave-Intelligence|Heatwaves in Guinea
Guinea_Bisssau_Climate_Risk_and_Future_Projections_Atlas|Guinea-Bissau Climate Risk and Future Projections Atlas
GUINEA_ONSET_OFFSET_LRS_ATLAS|Guinea: onset, cessation and length of the rainy season
GUINEE_ACCES_SANTE_DISTANCE_POPULATION_PREFECTURES|Guinea: access to healthcare by prefecture
GUINEE_ALERTES_EXTREMES_METEO_7_JOURS|Guinea: 7-day extreme weather alerts
GUINEE_BAC_CPGE_ANNALES_SUJETS_CORRIGES|BAC and CPGE Guinea
Guinee_Climat_Paludisme_TB_VIH|Guinea: climate, malaria, tuberculosis and HIV
GUINEE_TERRITOIRE_HABITE_POPULATION|Guinea: inhabited land and population
human-development-africa|Human Development in Africa, 2000-2024
idiouf-dashboard-meteo-italy|Italy Weather, Bellagio
idiouf-dashboard-meteo-senegal|Senegal Weather
idiouf-dashboard-meteo-sn|Senegal: weather bulletin and impacts
idiouf-dashboard-meteo-sn_rca|CAR Weather
ipc-car-acute-food-insecurity-2026|CAR: acute food insecurity (IPC)
joj-dakar2026-alerte-chaleur-sante|Dakar 2026 Youth Olympic Games: heat-health alerts
Malaria_Guinea_Bissau-Dashboard|Guinea-Bissau: malaria dashboard
Malaria_Guinea_Bissau_ARBOTHAI-EWS-Dashboard|Guinea-Bissau: malaria early warning (ARBOTHAI)
Malaria_Senegal_ARBOTHAI-EWS-Dashboard|Senegal: malaria early warning (ARBOTHAI)
MALARIA_VS_RAINFALL_MAPPING_SENEGAL_2025|Senegal: malaria and rainfall 2025
meteo-tanzania|Tanzania Weather, Dar es Salaam
meteorologue-id-rdc|Meteorologist ID, forecast bulletins for the DRC
meteorologue-id-senegal|Meteorologist ID, forecast bulletins for Senegal
NGAYO_MALARIA_CLIMATE_MODELING_SENEGAL|NGAYO: climate-malaria modelling in Senegal
Niger_Climate_Risk_and_Future_Projections_Atlas|Niger Climate Risk and Future Projections Atlas
NIGER_ONSET_OFFSET_LRS_ATLAS|Niger: onset, cessation and length of the rainy season
NIGERIA_CLIMATE_MALARIA_VECTRI_CMIP6_CSIDNET|Nigeria: climate and malaria, VECTRI and CMIP6
NIGERIA_MALARIA_VECTRI_CORDEX_DASHBOARD_CSIDNET|Nigeria: malaria, VECTRI and CORDEX
observatoire-senegal-climat-meteo|Senegal Climate and Weather Observatory
observatoire_3_maladies_burundi|Three Diseases Observatory, Burundi
observatoire_3_maladies_guinee_bissau|Three Diseases Observatory, Guinea-Bissau
observatoire_3_maladies_niger|Three Diseases Observatory, Niger
observatoire_3_maladies_rca|Three Diseases Observatory, CAR
observatoire_3_maladies_senegal|Three Diseases Observatory, Senegal
PaluClim-Senegal-Paludisme-Biologie-Climat|PaluClim Senegal: malaria, biology and climate
PALUDISME_GUINEE_MODELISATION_SPATIO_TEMPORELLE_INLA_PYTHON|Guinea: spatio-temporal malaria modelling (INLA)
PALUDISME_SENEGAL_MODELISATION_SPATIO_TEMPORELLE_INLA_PYTHON|Senegal: spatio-temporal malaria modelling (INLA)
PaluNiger-Paludisme-CPS-MILDA-Climat|PaluNiger: malaria, SMC, bed nets and climate
Parcours-WSL-Python-Climat|WSL and Python learning path for climate
presentation_dashboard_ccplp|Malaria in Senegal, first half of 2026 and outlook
RDC_ACCES_SANTE_DISTANCE_POPULATION_TERRITOIRES|DRC: access to healthcare by territory
RDC_TERRITOIRE_HABITE_POPULATION|DRC: inhabited land and population
Reussir-au-Lycee|Réussir au Lycée (high school success)
SCHISTO-CLIM-Cameroon|SCHISTO-CLIM: schistosomiasis and climate in Cameroon
SenAgriClim|SenAgriClim: agriculture and climate in Senegal
senegal-climate-health-observatory|Senegal Climate-Health Observatory
senegal-climate-vulnerability-atlas|Senegal Atlas: climate vulnerability
Senegal-Heatwave-Intelligence|Heatwaves in Senegal
senegal-socioeconomic-observatory|Senegal Socio-Economic Observatory
senegal-vectri-monthly-eir-dashboard|Senegal: monthly malaria transmission (EIR, VECTRI)
SENEGAL_ACCES_SANTE_DISTANCE_POPULATION_DISTRICTS|Senegal: access to healthcare by district
SENEGAL_ALERTES_EXTREMES_METEO_7_JOURS|Senegal: 7-day extreme weather alerts
SENEGAL_BAC_ANNALES_OFFICIELLES_ENTRAINEMENT|BAC Senegal
SENEGAL_CLIMAT_MNT_COLLOQUE_2026|Climate and NCDs in Senegal, 5th National Colloquium on NCDs
Senegal_Climate_Risk_and_Future_Projections|Senegal Climate Risk and Future Projections Atlas
Senegal_Climate_Risk_and_Vulnerability_Atlas|Senegal Atlas: climate risk and vulnerability
SENEGAL_DENGUE_SST_PREDICTABILITY_SPY4CAST|Senegal: dengue predictability from sea surface temperatures
SENEGAL_GUINEA_FIRE_SST_PREDICTABILITY_SPY4CAST|Senegal and Guinea: fire predictability from sea surface temperatures
SENEGAL_GUINEE_PALUDISME_CLIMAT_ALERTE|Senegal and Guinea: malaria, climate and early warning
SENEGAL_HEATWAVE_EARLY_WARNING|Heatwave early warning in Senegal
SENEGAL_MALARIA_EIR_SST_PREDICTABILITY_SPY4CAST|Senegal: malaria predictability from sea surface temperatures
SENEGAL_MALARIA_FORECAST_HUB|Senegal: malaria forecast model comparison
SENEGAL_ONSET_OFFSET_LRS_ATLAS|Senegal: onset, cessation and length of the rainy season
SENEGAL_TERRITOIRE_HABITE_POPULATION|Senegal: inhabited land and population
SENEGAL_ZONES_INONDABLES_EXPOSITION_3D|Senegal: flood-prone areas and exposure
SeroCOVID_Dakar_dashboard|SeroCOVID Dakar
SoilClim_Rotations|SoilClim: soils, climate and crop rotations
Solar-PV-Climate-Risk-Senegal-Guinea|Senegal and Guinea: solar energy and climate risk
Tanaff-Eau|Tanaff Water
UL-Informatique-IA-L1|Computing and AI, first-year Bachelor, University of Labé
V20-ENSO-Monitor|V20: El Niño and La Niña monitor
veille-agroclimatique-guinee|Guinea Agro-climatic Watch
veille-agroclimatique-rdc|DRC Agro-climatic Watch
veille-agroclimatique-senegal|Senegal Agro-climatic Watch
WASHINGTON_DC_MARYLAND_WEATHER_WATCH|Washington DC and Maryland Weather Watch
West-Africa-Heatwave-Intelligence|Heatwaves in West Africa'''.strip().split("\n"))
PAYS_EN = json.loads(r'''{"AC": "Ascension Island", "AD": "Andorra", "AE": "United Arab Emirates", "AF": "Afghanistan", "AG": "Antigua & Barbuda", "AI": "Anguilla", "AL": "Albania", "AM": "Armenia", "AO": "Angola", "AQ": "Antarctica", "AR": "Argentina", "AS": "American Samoa", "AT": "Austria", "AU": "Australia", "AW": "Aruba", "AX": "Åland Islands", "AZ": "Azerbaijan", "BA": "Bosnia & Herzegovina", "BB": "Barbados", "BD": "Bangladesh", "BE": "Belgium", "BF": "Burkina Faso", "BG": "Bulgaria", "BH": "Bahrain", "BI": "Burundi", "BJ": "Benin", "BL": "St. Barthélemy", "BM": "Bermuda", "BN": "Brunei", "BO": "Bolivia", "BQ": "Caribbean Netherlands", "BR": "Brazil", "BS": "Bahamas", "BT": "Bhutan", "BV": "Bouvet Island", "BW": "Botswana", "BY": "Belarus", "BZ": "Belize", "CA": "Canada", "CC": "Cocos (Keeling) Islands", "CD": "DR Congo", "CF": "Central African Republic", "CG": "Congo - Brazzaville", "CH": "Switzerland", "CI": "Côte d'Ivoire", "CK": "Cook Islands", "CL": "Chile", "CM": "Cameroon", "CN": "China", "CO": "Colombia", "CP": "Clipperton Island", "CQ": "Sark", "CR": "Costa Rica", "CU": "Cuba", "CV": "Cape Verde", "CW": "Curaçao", "CX": "Christmas Island", "CY": "Cyprus", "CZ": "Czechia", "DE": "Germany", "DG": "Diego Garcia", "DJ": "Djibouti", "DK": "Denmark", "DM": "Dominica", "DO": "Dominican Republic", "DZ": "Algeria", "EA": "Ceuta & Melilla", "EC": "Ecuador", "EE": "Estonia", "EG": "Egypt", "EH": "Western Sahara", "ER": "Eritrea", "ES": "Spain", "ET": "Ethiopia", "EU": "European Union", "EZ": "Eurozone", "FI": "Finland", "FJ": "Fiji", "FK": "Falkland Islands", "FM": "Micronesia", "FO": "Faroe Islands", "FR": "France", "GA": "Gabon", "GB": "United Kingdom", "GD": "Grenada", "GE": "Georgia", "GF": "French Guiana", "GG": "Guernsey", "GH": "Ghana", "GI": "Gibraltar", "GL": "Greenland", "GM": "Gambia", "GN": "Guinea", "GP": "Guadeloupe", "GQ": "Equatorial Guinea", "GR": "Greece", "GS": "South Georgia & South Sandwich Islands", "GT": "Guatemala", "GU": "Guam", "GW": "Guinea-Bissau", "GY": "Guyana", "HK": "Hong Kong SAR China", "HM": "Heard & McDonald Islands", "HN": "Honduras", "HR": "Croatia", "HT": "Haiti", "HU": "Hungary", "IC": "Canary Islands", "ID": "Indonesia", "IE": "Ireland", "IL": "Israel", "IM": "Isle of Man", "IN": "India", "IO": "British Indian Ocean Territory", "IQ": "Iraq", "IR": "Iran", "IS": "Iceland", "IT": "Italy", "JE": "Jersey", "JM": "Jamaica", "JO": "Jordan", "JP": "Japan", "KE": "Kenya", "KG": "Kyrgyzstan", "KH": "Cambodia", "KI": "Kiribati", "KM": "Comoros", "KN": "St. Kitts & Nevis", "KP": "North Korea", "KR": "South Korea", "KW": "Kuwait", "KY": "Cayman Islands", "KZ": "Kazakhstan", "LA": "Laos", "LB": "Lebanon", "LC": "St. Lucia", "LI": "Liechtenstein", "LK": "Sri Lanka", "LR": "Liberia", "LS": "Lesotho", "LT": "Lithuania", "LU": "Luxembourg", "LV": "Latvia", "LY": "Libya", "MA": "Morocco", "MC": "Monaco", "MD": "Moldova", "ME": "Montenegro", "MF": "St. Martin", "MG": "Madagascar", "MH": "Marshall Islands", "MK": "North Macedonia", "ML": "Mali", "MM": "Myanmar (Burma)", "MN": "Mongolia", "MO": "Macao SAR China", "MP": "Northern Mariana Islands", "MQ": "Martinique", "MR": "Mauritania", "MS": "Montserrat", "MT": "Malta", "MU": "Mauritius", "MV": "Maldives", "MW": "Malawi", "MX": "Mexico", "MY": "Malaysia", "MZ": "Mozambique", "NA": "Namibia", "NC": "New Caledonia", "NE": "Niger", "NF": "Norfolk Island", "NG": "Nigeria", "NI": "Nicaragua", "NL": "Netherlands", "NO": "Norway", "NP": "Nepal", "NR": "Nauru", "NU": "Niue", "NZ": "New Zealand", "OM": "Oman", "PA": "Panama", "PE": "Peru", "PF": "French Polynesia", "PG": "Papua New Guinea", "PH": "Philippines", "PK": "Pakistan", "PL": "Poland", "PM": "St. Pierre & Miquelon", "PN": "Pitcairn Islands", "PR": "Puerto Rico", "PS": "Palestinian Territories", "PT": "Portugal", "PW": "Palau", "PY": "Paraguay", "QA": "Qatar", "QO": "Outlying Oceania", "RE": "Réunion", "RO": "Romania", "RS": "Serbia", "RU": "Russia", "RW": "Rwanda", "SA": "Saudi Arabia", "SB": "Solomon Islands", "SC": "Seychelles", "SD": "Sudan", "SE": "Sweden", "SG": "Singapore", "SH": "St. Helena", "SI": "Slovenia", "SJ": "Svalbard & Jan Mayen", "SK": "Slovakia", "SL": "Sierra Leone", "SM": "San Marino", "SN": "Senegal", "SO": "Somalia", "SR": "Suriname", "SS": "South Sudan", "ST": "São Tomé & Príncipe", "SV": "El Salvador", "SX": "Sint Maarten", "SY": "Syria", "SZ": "Eswatini", "TA": "Tristan da Cunha", "TC": "Turks & Caicos Islands", "TD": "Chad", "TF": "French Southern Territories", "TG": "Togo", "TH": "Thailand", "TJ": "Tajikistan", "TK": "Tokelau", "TL": "Timor-Leste", "TM": "Turkmenistan", "TN": "Tunisia", "TO": "Tonga", "TR": "Türkiye", "TT": "Trinidad & Tobago", "TV": "Tuvalu", "TW": "Taiwan", "TZ": "Tanzania", "UA": "Ukraine", "UG": "Uganda", "UM": "U.S. Outlying Islands", "UN": "United Nations", "US": "United States", "UY": "Uruguay", "UZ": "Uzbekistan", "VA": "Vatican City", "VC": "St. Vincent & Grenadines", "VE": "Venezuela", "VG": "British Virgin Islands", "VI": "U.S. Virgin Islands", "VN": "Vietnam", "VU": "Vanuatu", "WF": "Wallis & Futuna", "WS": "Samoa", "XA": "Pseudo-Accents", "XB": "Pseudo-Bidi", "XK": "Kosovo", "YE": "Yemen", "YT": "Mayotte", "ZA": "South Africa", "ZM": "Zambia", "ZW": "Zimbabwe", "ZZ": "Unknown Region"}''')
MOIS_EN = "January February March April May June July August September October November December".split()


def anglais(html, cat):
    fr_pays = {v: PAYS_EN.get(k, v) for k, v in PAYS.items()}
    fr_lang = {v: k for k, v in LANG.items()}
    noms = {propre(v[0]): CAT_EN[i] for i, v in cat.items() if i in CAT_EN}
    manque = set()
    chiffres = lambda t: re.sub(r"(\d)[\u202f\xa0 ](?=\d{3}(?!\d))", r"\1,", re.sub(r"(\d),(\d)(?=[\u202f\xa0 ]?%)", r"\1.\2", t)).replace("\u202f%", "%").replace("\xa0%", "%").replace(" %", "%")
    vis = lambda n: chiffres(n) + (" visit" if re.sub(r"\D", "", n) in ("0", "1") and re.sub(r"\D", "", n) == "1" else " visits")
    mois = lambda m: MOIS_EN[MOIS.index(m)]
    D = r"(\d+|1er) (" + "|".join(MOIS) + r") (\d{4})"
    jour = lambda m, k=1: f"{m[k].replace('1er', '1')} {mois(m[k + 1])} {m[k + 2]}"
    regles = [
        (r"^[\d\s\u202f\xa0,%.]+$", lambda m: chiffres(m[0])),
        (r"^(\d\d)/(\d\d)$", lambda m: f"{int(m[1])} {MOIS_EN[int(m[2]) - 1][:3]}"),
        (r"^" + D + r" à (\d+) h (\d\d)$", lambda m: f"{jour(m)} at {int(m[4]):02d}:{m[5]}"),
        (r"^visites depuis le " + D + "$", lambda m: f"visits since {jour(m)}"),
        (r"^Le compteur enregistre les visites depuis le " + D + r"\. Les visites plus anciennes ne sont pas connues\.$", lambda m: f"The counter has recorded visits since {jour(m)}. Earlier visits are not known."),
        (r"^" + D + r" : ([\d\s\u202f]+) visites?$", lambda m: f"{jour(m)}: {vis(m[4])}"),
        (r"^(\d+) h : ([\d\s\u202f]+) visites?$", lambda m: f"{int(m[1]):02d}:00: {vis(m[2])}"),
        (r"^(" + "|".join(m.capitalize() for m in MOIS) + r") (\d{4})$", lambda m: f"{mois(m[1].lower())} {m[2]}"),
        (r"^visites, en (\d+) jours? de suivi$", lambda m: f"visits, over {m[1]} day{'' if m[1] == '1' else 's'} of tracking"),
        (r"^dont ([\d\s\u202f]+) en (" + "|".join(MOIS) + r")$", lambda m: f"including {chiffres(m[1])} in {mois(m[2])}"),
        (r"^(\d+) h - (\d+) h$", lambda m: f"{int(m[1]):02d}:00 - {int(m[2]):02d}:00"),
        (r"^Visites selon l'heure, maximum à (\d+) h$", lambda m: f"Visits by hour, peak at {int(m[1]):02d}:00"),
        (r"^([\d\s\u202f]+ %) des visites$", lambda m: chiffres(m[1]) + " of visits"),
        (r"^([\d\s\u202f]+) documents? ouverts?$", lambda m: f"{chiffres(m[1])} document{'' if m[1] == '1' else 's'} opened"),
        (r"^pays, surtout le Sénégal et la Guinée \((\d+) %\)$", lambda m: f"countries, mostly Senegal and Guinea ({m[1]}%)"),
        (r"^([\d\s\u202f]+) ont reçu au moins une visite, ([\d\s\u202f]+) n'en ont pas encore reçu(?: et ([\d\s\u202f]+) ne sont pas encore mesurés)?\.$",
         lambda m: f"{chiffres(m[1])} have received at least one visit" + (f", {chiffres(m[2])} have not yet and {chiffres(m[3])} are not measured yet." if m[3] else f" and {chiffres(m[2])} have not yet.")),
    ]

    def mot(t):
        if t in EN:
            return EN[t]
        if t in noms:
            return noms[t]
        if t in fr_pays:
            return fr_pays[t]
        if t in fr_lang:
            return fr_lang[t]
        for r, f in regles:
            m = re.match(r, t)
            if m:
                return f(m)
        m = re.match(r"^([\U0001F1E6-\U0001F1FF]{2}) (.+)$", t)
        if m and m[2] in fr_pays:
            return f"{m[1]} {fr_pays[m[2]]}"
        m = re.match(r"^(.+) : ([\d\s\u202f]+)$", t)
        if m and m[1] in fr_pays:
            return f"{fr_pays[m[1]]}: {chiffres(m[2])}"
        m = re.match(r"^(Carte des visites en Afrique|Appareils|Langues|Systèmes|Navigateurs) : (.*)$", t)
        if m:
            tete = {"Carte des visites en Afrique": "Map of visits in Africa"}.get(m[1]) or EN[m[1]]
            part = lambda x: re.sub(r"^(.+?) ([\d\s\u202f,]+%?)$", lambda q: f"{EN.get(q[1]) or fr_pays.get(q[1]) or fr_lang.get(q[1]) or q[1]} {chiffres(q[2])}", x)
            return tete + ": " + ", ".join(part(x) for x in re.split(r", (?!iPad)", m[2]))
        manque.add(t)
        return t

    def seg(t):
        b = H.unescape(t)
        n = b.strip()
        return t if not n else b[:len(b) - len(b.lstrip())] + mot(n) + b[len(b.rstrip()):]

    ech = lambda t: H.escape(t, quote=False)
    html = re.sub(r">([^<]+)<", lambda m: ">" + ech(seg(m[1])) + "<", html)
    html = re.sub(r'\b(aria-label|title|placeholder)="([^"]*)"', lambda m: f'{m[1]}="{H.escape(seg(m[2]), quote=True).replace("&#x27;", chr(39))}"', html)
    wa = "https://wa.me/?text=" + urllib.parse.quote("""📊 *Dr Ibrahima Diouf's platforms and dashboards*

Baccalaureate exam papers, malaria, heatwaves, climate and health: *all the tools and their live statistics*.

👉 https://ibrahimadiouf.com/statistics""")
    html = re.sub(r'https://wa\.me/\?text=[^"]+', lambda m: wa, html)
    html = html.replace('href="/bilan-', 'href="/report-').replace("/bilan-en-direct/bilan-visites", "/bilan-en-direct/visits-report")
    html = html.replace("<span>Countries</span><b>", "<span>Country</span><b>")
    html = html.replace("subject=Message%20depuis%20vos%20plateformes", "subject=Message%20from%20your%20platforms")
    return html, manque


LANGUE = '''<script id="langue">(function(){try{var q=location.search.match(/[?&]moi=([01])/);if(q){if(q[1]==='1')localStorage.setItem('skipgc','t');else localStorage.removeItem('skipgc')}}catch(e){}
if(/[?&]moi=/.test(location.search))return;var v=null;try{v=localStorage.getItem('idd_lang')}catch(e){}
if(v!=='fr'&&v!=='en')v=((navigator.languages&&navigator.languages[0])||navigator.language||'fr').toLowerCase().indexOf('fr')===0?'fr':'en';
if(v==='en'&&!/bot|crawl|spider|preview|facebookexternalhit|whatsapp|linkedin/i.test(navigator.userAgent)&&!/[?&]lang=fr/.test(location.search))location.replace('/statistics'+location.hash)})()</script>'''
ALTERNE = '''<link rel="alternate" hreflang="fr" href="https://ibrahimadiouf.com/statistiques" />
<link rel="alternate" hreflang="en" href="https://ibrahimadiouf.com/statistics" />'''


def boutons_langue(l):
    return "".join(f'<a class="tbtn q-lg" id="lang-{k}" data-lang="{k}" href="/{u}" hreflang="{k}"{" aria-current=\"true\"" if k == l else ""} aria-label="{n}">{k.upper()}</a>' for k, u, n in (("fr", "statistiques", "Français"), ("en", "statistics", "English")))


def page_anglaise(fr, cat):
    en = fr.replace('<html lang="fr">', '<html lang="en">', 1)
    en = re.sub(r'<script id="langue">.*?</script>\n?', "", en, flags=re.S)
    en = en.replace(boutons_langue("fr"), "@LG@")
    manque = set()
    for b in ("header", "main", "footer"):
        def tr(m):
            t, k = anglais(m[0], cat)
            manque.update(k)
            return t
        en, n = re.subn(rf"<{b}[ >].*?</{b}>", tr, en, count=1, flags=re.S)
        if n != 1:
            sys.exit("Structure non reconnue pour la page anglaise.")
    en = en.replace("@LG@", boutons_langue("en"))
    tete, reste = en.split("</head>", 1)
    tete = tete.replace("og-statistiques.jpg", "og-statistics.jpg").replace("Plateformes et tableaux de bord du Dr Ibrahima Diouf, statistiques en direct", "Dr Ibrahima Diouf's platforms and dashboards, live statistics")
    tete = tete.replace("Annales du BAC, paludisme, vagues de chaleur, climat et santé : qui consulte ces outils, d'où et quand.", EN["Annales du BAC, paludisme, vagues de chaleur, climat et santé : qui consulte ces outils, d'où et quand."])
    for a, z in (("Statistiques de visites - Dr. Ibrahima DIOUF", "Visit statistics - Dr. Ibrahima DIOUF"), ("Visites des plateformes, des tableaux de bord et du site", "Visits to the platforms, dashboards and website"),
                 ('og:url" content="https://ibrahimadiouf.com/statistiques', 'og:url" content="https://ibrahimadiouf.com/statistics'), ('canonical" href="https://ibrahimadiouf.com/statistiques', 'canonical" href="https://ibrahimadiouf.com/statistics'),
                 ("Physicien, scientifique climat et santé, auteur principal du GIEC AR7", "Physicist, climate and health scientist, IPCC AR7 Lead Author")):
        tete = tete.replace(a, z)
    manque = {t for t in manque if not re.match(r"(BAC (Guinée|Sénégal|Bénin) - |FR$|EN$|©|·|-$)", t)}
    if manque:
        print("Laissé tel quel dans la version anglaise :", " | ".join(sorted(manque))[:1500])
    return tete + "</head>" + reste


def principal():
    if not TOKEN:
        sys.exit("Secret GOATCOUNTER_TOKEN absent : l'ajouter dans Settings > Secrets and variables > Actions.")
    ancienne = open(PAGE, encoding="utf-8").read()
    now, hits, jours, heures, det = lire()
    cat, sans = catalogue(ancienne)
    corps = construire(now, hits, jours, heures, det, cat, sans)
    neuve, n = re.subn(r"<main.*?</main>", lambda m: corps, ancienne, flags=re.S)
    if n != 1:
        sys.exit("Structure de statistiques.html non reconnue : page laissée telle quelle.")
    neuve = re.sub(r"<style>.*?</style>", lambda m: "<style>" + STYLE + "</style>", neuve, count=1, flags=re.S)
    neuve, n = re.subn(r"<script>\s*document\.getElementById\('yr'\).*?</script>", lambda m: "<script>" + SCRIPT + "</script>", neuve, count=1, flags=re.S)
    if n != 1:
        sys.exit("Script de statistiques.html non reconnu : page laissée telle quelle.")
    # sélecteur de langue et choix automatique
    neuve = re.sub(r'\n?<script id="langue">.*?</script>|\n?<link rel="alternate" hreflang="[^>]*>', "", neuve, flags=re.S)
    neuve = neuve.replace('<meta charset="utf-8" />', '<meta charset="utf-8" />\n' + LANGUE + "\n" + ALTERNE, 1)
    neuve = re.sub(r'(?:<a class="tbtn q-lg".*?</a>)+', "", neuve, flags=re.S)
    neuve, n = re.subn(r'(<button class="tbtn" id="theme".*?</button>)', lambda m: m[1] + boutons_langue("fr"), neuve, count=1, flags=re.S)
    if n != 1:
        sys.exit("En-tête de statistiques.html non reconnu : page laissée telle quelle.")
    neuve = re.sub(r'\s*<a href="/statistiques" class="on"[^>]*>Statistiques</a>', "", neuve)
    neuve = neuve.replace('<a href="/contact">Contact</a>\n      </nav>', '<a href="/statistiques" class="on" aria-current="page">Statistiques</a>\n        <a href="/contact">Contact</a>\n      </nav>', 1)
    # image d'aperçu pour WhatsApp et LinkedIn
    neuve = re.sub(r"https://ibrahimadiouf\.com/og-(?:image|statistiques)\.jpg", "https://ibrahimadiouf.com/og-statistiques.jpg", neuve)
    neuve = re.sub(r'(og:image:alt" content=")[^"]*', r"\1Plateformes et tableaux de bord du Dr Ibrahima Diouf, statistiques en direct", neuve)
    neuve = re.sub(r'(<meta (?:name="description"|property="og:description") content=")[^"]*', r"\1Annales du BAC, paludisme, vagues de chaleur, climat et santé : qui consulte ces outils, d'où et quand.", neuve)
    anglaise = page_anglaise(neuve, cat)
    sansdate = lambda t: re.sub(r'<span id="maj">.*?</span>', "", t)
    if sansdate(neuve) == sansdate(ancienne) and os.path.exists(PAGE_EN):
        print("Aucune nouvelle visite.")
        return
    open(PAGE, "w", encoding="utf-8").write(neuve)
    open(PAGE_EN, "w", encoding="utf-8").write(anglaise)
    print("Page mise à jour :", sum(h["count"] for h in hits), "visites,", len(cat), "tableaux de bord,", len(sans), "sans compteur")


if __name__ == "__main__":
    principal()
