import csv, json, re, pyarrow.parquet as pq
from collections import defaultdict

rows = pq.read_table('zenml.parquet').to_pylist()

def is_rag(x):
    blob = ' '.join([x['techniques_tags'] or '', x['extra_tags'] or '', x['short_summary'] or ''])
    return bool(re.search(r'\brag\b|retrieval', blob, re.I))

# entries that are roundtables, multi-company panels, or unnamed clients -> not a single company
MULTI = re.compile(r'_/|,\s|various|unspecified|_/_|^a (bank|large|major|technology|fintech)|^an? |kearns|fernandes|genaiic|hiflylabs|galileo|convirza|airbyte|wordsmith2|payfit|databricks,_', re.I)
DROP = {'digit'}

# manual display names + HQ + size band for the ones whose slugs are unclear
DISPLAY = {
    'aws': 'AWS (Amazon Web Services)', 'aws_(alexa)': 'Amazon Alexa (AWS)', 'aws_sales': 'AWS Sales',
    'nvida_/_lepton': None, 'nvidia': 'NVIDIA', 'amd_/_somite_ai_/_upstage_/_rambler_ai': None,
    'ai21': 'AI21 Labs', 'exa': 'Exa', 'exa.ai': 'Exa', 'ai21labs': 'AI21 Labs',
    '42q': '42Q (Sanmina)', 'apoidea_group': 'Apoidea Group', 'bayezian_limited': 'Bayezian',
    'build_great_ai': 'Build Great AI', 'gardenia_technologies': 'Gardenia Technologies',
    'ninth_wave': 'Ninth Wave', 'vxceed': 'vXceed', 'edsdev': 'EDS Dev',
    'yours': None, 'your360': 'Your360', 'wobby': 'Wobby', 'mowie': 'Mowie',
    'fuzzy_labs': 'Fuzzy Labs', 'chaos_labs': 'Chaos Labs', 'cognition': 'Cognition (Devin)',
    'devin': 'Cognition (Devin)', 'factory': 'Factory', 'factory.ai': 'Factory',
    'codeium': 'Windsurf (Codeium)', 'windsurf': 'Windsurf', 'cline': 'Cline',
    'cursor': 'Cursor (Anysphere)', 'anyscale': 'Anyscale', 'anzen': 'Anzen',
    'alice': 'Alice (11x)', 'ecomm': 'eComm', 'union': 'Union', 'craft': 'Craft', 'maia': 'Matillion (Maya)', 'rest': 'Rest', 'cdl': 'CDL', 'quic': 'Quic', 'patch': 'Patch', 'thomas': 'Thomas', '11x': '11x', 'captide': 'Captide', 'fintool': 'Fintool',
    'heurist_finance': 'Heurist Finance', 'linqalpha': 'LinqAlpha', 'octus': 'Octus',
    'prophero': 'Prophero', 'ringg': 'Ringg AI', 'rox': 'Rox', 'taralli': 'Taralli',
    'tendos_ai': 'Tendos AI', 'toqan': 'Toqan (Fujitsu)', 'totogi': 'Totogi',
    'tpconnects': 'TPConnects', 'trinity': 'Trinity', 'unblocked': 'Unblocked',
    'unify': 'Unify', 'varick_agents': 'Varick Agents', 'vectorize': 'Vectorize',
    'vellum': 'Vellum', 'whyhow': 'WhyHow.AI', 'wordsmith': 'Wordsmith',
    'xelix': 'Xelix', 'xomnia': 'Xomnia', 'zeb': 'zeb', 'zencity': 'ZenCity',
    'anomalo': 'Anomalo', 'airia': 'Airia', 'aitropos': 'Aitropos', 'arklex': 'Arklex',
    'articul8': 'Articul8', 'asterrave': 'Asterrave', 'athena_intelligence': 'Athena Intelligence',
    'axonious': 'Axonious', 'beams': 'Beams', 'benchsci': 'BenchSci', 'bolbeck': 'Bolbeck',
    'braintrust': 'Braintrust', 'cambrium': 'Cambrium', 'captide': 'Captide',
    'circuitry.ai': 'Circuitry.ai', 'cleric': 'Cleric', 'clickforce': 'ClickForce',
    'climatealigned': 'ClimateAligned', 'clipping': 'Clipping', 'composo': 'Composo',
    'contextual': 'Contextual AI', 'contextual_ai': 'Contextual AI', 'core_marine': 'Core Marine',
    'coveo': 'Coveo', 'danswer': 'Danswer (Onyx)', 'dataherald': 'Dataherald',
    'dataworkz': 'Dataworkz', 'delphi': 'Delphi', 'digits': 'Digits', 'dust': 'Dust',
    'earmark': 'Earmark', 'elevenlabs': 'ElevenLabs', 'ema': 'Ema', 'entelligence': 'Entelligence',
    'esgpedia': 'ESGpedia', 'espark': 'eSpark', 'explai': 'Explai', 'faber_labs': 'Faber Labs',
    'femmflo': 'FemmFlo', 'fiddler': 'Fiddler AI', 'floqast': 'FloQast', 'ghostwriter': 'Ghostwriter',
    'glowe': 'Glowe', 'gradient_labs': 'Gradient Labs', 'guardoc': 'Guardoc',
    'handmade.com': 'Handmade.com', 'hansard': 'Hansard', 'healio': 'Healio',
    'hex': 'Hex', 'honeycomb': 'Honeycomb', 'hornet': 'Hornet', 'humanloop': 'Humanloop',
    'idealo': 'idealo', 'idiada': 'IDIADA', 'idinsight': 'IDinsight', 'incident.io': 'incident.io',
    'inrix': 'INRIX', 'intellectai': 'IntellectAI', 'invento_robotics': 'Invento Robotics',
    'kapa.ai': 'Kapa.ai', 'kentauros_ai': 'Kentauros AI', 'kepler': 'Kepler', 'kilo': 'Kilo',
    'komodor': 'Komodor', 'lease_end': 'Lease End', 'legora': 'Legora', 'lexbe': 'Lexbe',
    'lexmed': 'Lexmed', 'liberty_it': 'Liberty IT', 'listenlabs': 'Listen Labs', 'loka': 'Loka',
    'lorikeet': 'Lorikeet', 'love_without_sound': 'Love Without Sound', 'malt': 'Malt',
    'manus': 'Manus', 'manus_ai': 'Manus', 'mark43': 'Mark43', 'maven_clinic': 'Maven Clinic',
    'medable': 'Medable', 'merantix': 'Merantix', 'merge': 'Merge', 'mintlify': 'Mintlify',
    'mixedbread': 'mixedbread', 'mixedbread_ai': 'mixedbread', 'mlflow': 'MLflow (Databricks)',
    'mnp': 'MNP', 'moveworks': 'Moveworks', 'narrateai': 'NarrateAI', 'natera': 'Natera',
    'nearpod': 'Nearpod', 'needl.ai': 'Needl.ai', 'neople': 'Neople', 'new_computer': 'New Computer',
    'newday': 'NewDay', 'nib': 'nib', 'nova_escola': 'Nova Escola', 'olx': 'OLX', 'omv': 'OMV',
    'oneadvanced': 'OneAdvanced', 'opendev': 'OpenDev', 'opengpa': 'OpenGPA', 'openpipe': 'OpenPipe',
    'orbital': 'Orbital', 'osram': 'ams OSRAM', 'otter': 'Otter.ai', 'owkin': 'Owkin',
    'parameta': 'Parameta Solutions', 'patho_ai': 'Patho AI', 'patronus_ai': 'Patronus AI',
    'pdi': 'PDI Technologies', 'personize.ai': 'Personize.ai', 'petercat.ai': 'PeterCat.ai',
    'picnic': 'Picnic', 'pictet_am': 'Pictet Asset Management', 'popsa': 'Popsa',
    'predictionguard': 'Prediction Guard', 'prolego': 'Prolego', 'propel': 'Propel',
    'pulsemcp': 'PulseMCP', 'q4': 'Q4', 'qlik': 'Qlik', 'radian': 'Radian', 'rakuten': 'Rakuten',
    'rasgo': 'Rasgo', 'reducto': 'Reducto', 'reforge': 'Reforge', 'rest': None,
    'rhi_magnesita': 'RHI Magnesita', 'rio_tinto': 'Rio Tinto', 'ripple': 'Ripple',
    'riskspan': 'RiskSpan', 'sakana': 'Sakana AI', 'samsung': 'Samsung', 'segment': 'Twilio Segment',
    'shipstation': 'ShipStation', 'shortwave': 'Shortwave', 'showme': 'ShowMe',
    'skai': 'Skai', 'smartling': 'Smartling', 'smith.ai': 'Smith.ai', 'snorkel': 'Snorkel AI',
    'snowflake': 'Snowflake', 'sourcegraph': 'Sourcegraph', 'splunk': 'Splunk (Cisco)',
    'statista': 'Statista', 'superhuman': 'Superhuman', 'superlinked': 'Superlinked',
    'tabs': 'Tabs', 'target': 'Target', 'tastewise': 'Tastewise', 'teads': 'Teads',
    'telus': 'TELUS', 'thinking_machines': 'Thinking Machines', 'thumbtack': 'Thumbtack',
    'tiger_data': 'Tiger Data', 'totvs': 'TOTVS', 'tp_icap': 'TP ICAP', 'trace3': 'Trace3',
    'trainline': 'Trainline', 'trane': 'Trane', 'trellix': 'Trellix', 'trigent_software': 'Trigent Software',
    'turbopuffer': 'Turbopuffer', 'twelve_labs': 'TwelveLabs', 'twilio': 'Twilio',
    'untold_studios': 'Untold Studios', 'upwork': 'Upwork', 'vespa': 'Vespa',
    'vira_health': 'Vira Health', 'wakam': 'Wakam', 'wayfair': 'Wayfair', 'weaviate': 'Weaviate',
    'wesco': 'Wesco', 'wex': 'WEX', 'whoop': 'WHOOP', 'williams_sonoma': 'Williams-Sonoma',
    'wipro_pari': 'Wipro PARI', 'wood_mackenzie': 'Wood Mackenzie', 'woolworths': 'Woolworths Group',
    'wroclaw_medical_university': 'Wroclaw Medical University', 'xcel_energy': 'Xcel Energy',
    'yelp': 'Yelp', 'zalando': 'Zalando', 'zenity': 'Zenity', 'zoom': 'Zoom',
    'astrazeneca': 'AstraZeneca', 'accolade': 'Accolade', 'activeloop': 'Activeloop',
    'acxiom': 'Acxiom', 'aderant': 'Aderant', 'adobe': 'Adobe', 'adp': 'ADP', 'adyen': 'Adyen',
    'aetion': 'Aetion', 'agoda': 'Agoda', 'aimpoint_digital': 'Aimpoint Digital',
    'alibaba': 'Alibaba', 'alipay': 'Alipay (Ant Group)', 'alixpartners': 'AlixPartners',
    'allianz_direct': 'Allianz Direct', 'altana': 'Altana', 'altruist': 'Altruist',
    'amberflo': 'Amberflo', 'amplitude': 'Amplitude', 'apollo_tyres': 'Apollo Tyres',
    'applaud': 'Applaud', 'applied_commute': 'Applied Commute', 'arcane': 'Arcane (RBC)',
    'arize': 'Arize AI', 'atlassian': 'Atlassian', 'autoscout24': 'AutoScout24',
    'bank_centercredit_(bcc)': 'Bank CenterCredit (BCC)', 'bell': 'Bell Canada',
    'blablacar': 'BlaBlaCar', 'blackrock': 'BlackRock', 'block_(square)': 'Block (Square)',
    'bloomberg_media': 'Bloomberg Media', 'bny_mellon': 'BNY Mellon', 'bonnier_news': 'Bonnier News',
    'booking': 'Booking.com', 'booking.com': 'Booking.com', 'bosch': 'Bosch',
    'brex': 'Brex', 'bridgewater': 'Bridgewater Associates', 'british_telecom': 'BT Group',
    'bt': 'BT Group', 'bundesliga': 'Bundesliga', 'bunq': 'bunq', 'buzzfeed': 'BuzzFeed',
    'canva': 'Canva', 'capgemini': 'Capgemini', 'cbre': 'CBRE', 'checkr': 'Checkr',
    'choco': 'Choco', 'chromadb': 'Chroma', 'cisco': 'Cisco', 'clari': 'Clari',
    'co-op': 'Co-op (UK)', 'cognizant': 'Cognizant', 'comet': 'Comet ML',
    'commonwealth_bank_of_australia': 'Commonwealth Bank of Australia',
    'couchbase': 'Couchbase', 'coupang': 'Coupang', 'daisy_health': 'Daisy Health',
    'datastax': 'DataStax', 'deloitte': 'Deloitte', 'deutsche_telekom': 'Deutsche Telekom',
    'discord': 'Discord', 'docetl': 'DocETL', 'docusign': 'DocuSign', 'dotdash': 'Dotdash Meredith',
    'druva': 'Druva', 'dtdc': 'DTDC', 'duolingo': 'Duolingo', 'dxc': 'DXC Technology',
    'electrolux': 'Electrolux', 'ericsson': 'Ericsson', 'etsy': 'Etsy', 'factiva': 'Factiva (Dow Jones)',
    'factset': 'FactSet', 'fanatics_betting': 'Fanatics Betting & Gaming',
    'fanatics_collectibles': 'Fanatics Collectibles', 'fanduel': 'FanDuel', 'farfetch': 'Farfetch',
    'fidelity_investments': 'Fidelity Investments', 'figma': 'Figma', 'fitch_group': 'Fitch Group',
    'flo_health': 'Flo Health', 'ford': 'Ford', 'formula_1': 'Formula 1', 'fujitsu': 'Fujitsu',
    'gates_foundation': 'Gates Foundation', 'geico': 'GEICO', 'georgia-pacific': 'Georgia-Pacific',
    'globant': 'Globant', 'godaddy': 'GoDaddy', 'gong': 'Gong', 'grainger': 'Grainger',
    'halliburton': 'Halliburton', 'hapag-lloyd': 'Hapag-Lloyd', 'harvard': 'Harvard Business School',
    'hdi': 'HDI Global', 'heineken': 'Heineken', 'hema': 'HEMA', 'hexagon': 'Hexagon',
    'hitachi': 'Hitachi', 'honeybook': 'HoneyBook', 'hotelplan_suisse': 'Hotelplan Suisse',
    'hp': 'HP', 'hpe_zerto': 'HPE (Zerto)', 'hubspot': 'HubSpot', 'huggingface': 'Hugging Face',
    'ibm': 'IBM', 'ifood': 'iFood', 'ikea': 'IKEA', 'indegene': 'Indegene', 'infosys': 'Infosys',
    'infosys_topaz': 'Infosys Topaz', 'insurancedekho': 'InsuranceDekho', 'jabil': 'Jabil',
    'jefferies': 'Jefferies', 'jetblue': 'JetBlue', 'johns_hopkins': 'Johns Hopkins University',
    'j.p._morgan_chase': 'JPMorgan Chase', 'kolomolo': 'Kolomolo', 'lendingtree': 'LendingTree',
    'lg_u+': 'LG U+', 'lloyds_banking': 'Lloyds Banking Group',
    'london_stock_exchange_group': 'LSEG', 'lseg': 'LSEG', 'lyft': 'Lyft', 'madrigal': 'Madrigal',
    'manulife': 'Manulife', 'marsh_mclennan': 'Marsh McLennan', 'mary_technology': 'Mary Technology',
    'mastercard': 'Mastercard', 'mbc_shahid': 'MBC Shahid', 'mercari': 'Mercari',
    'mercadolibre': 'Mercado Libre', 'mercado_libre': 'Mercado Libre', 'microsoft': 'Microsoft',
    'miro': 'Miro', 'moderna': 'Moderna', 'monday': 'monday.com', 'monday.com': 'monday.com',
    'mongodb': 'MongoDB', 'morgan_stanley': 'Morgan Stanley', 'mrh_trowe': 'T. Rowe Price',
    'nearpod2': 'Nearpod', 'netflix': 'Netflix', 'new_relic': 'New Relic',
    'nippon_india_mutual_fund': 'Nippon India Mutual Fund', 'northwestern_mutual': 'Northwestern Mutual',
    'novartis': 'Novartis', 'nubank': 'Nubank', 'numbers_station': 'Numbers Station',
    'nvidia': 'NVIDIA', 'openai': 'OpenAI', 'oracle': 'Oracle', 'otter2': 'Otter.ai',
    'paypay': 'PayPay', 'payu': 'PayU', 'perplexity': 'Perplexity', 'perplexity_ai': 'Perplexity',
    'philadelphia_union': 'Philadelphia Union', 'philips': 'Philips', 'postman': 'Postman',
    'principal_financial': 'Principal Financial', 'providence': 'Providence Health',
    'prudential': 'Prudential', 'quantumblack': 'QuantumBlack (McKinsey)', 'ragas': 'Ragas',
    'razorpay': 'Razorpay', 'replit': 'Replit', 'resemble_ai': 'Resemble AI',
    'salesforce': 'Salesforce', 'santalucía_seguros': 'Santalucía Seguros',
    'schneider_electric': 'Schneider Electric', 'sega_europe': 'SEGA Europe',
    'servicenow': 'ServiceNow', 'shopify': 'Shopify', 'sixt': 'SIXT', 'slack': 'Slack',
    'spotify': 'Spotify', 'stack_overflow': 'Stack Overflow', 'stripe': 'Stripe',
    'swedish_tax_authority': 'Swedish Tax Authority (Skatteverket)', 'swiggy': 'Swiggy',
    'swisscom': 'Swisscom', 'sword_health': 'Sword Health', 'syngenta': 'Syngenta',
    'thomson_reuters': 'Thomson Reuters', 'thoughtworks': 'Thoughtworks', 'tokyo_electron': 'Tokyo Electron',
    'toyota': 'Toyota', 'tyson_foods': 'Tyson Foods', 'uber': 'Uber', 'us_bank': 'U.S. Bank',
    'vanguard': 'Vanguard', 'vercel': 'Vercel', 'verisk': 'Verisk', 'vimeo': 'Vimeo',
    'volvo': 'Volvo Group', 'wealthsimple': 'Wealthsimple', 'weights_&_biases': 'Weights & Biases',
    'writer': 'Writer', 'wix': 'Wix', 'zapier': 'Zapier', 'libu_labs': 'Lubu Labs',
    'lubu_labs': 'Lubu Labs', 'lyft2': 'Lyft', 'natera2': 'Natera', 'salesforce2': 'Salesforce',
    'ebay': 'eBay', 'instacart': 'Instacart', 'intercom': 'Intercom', 'intuit': 'Intuit',
    'linkedin': 'LinkedIn', 'meta': 'Meta', 'notion': 'Notion', 'pinterest': 'Pinterest',
    'ramp': 'Ramp', 'rippling': 'Rippling', 'rocket': 'Rocket Companies', 'sierra': 'Sierra',
    'glean': 'Glean', 'google': 'Google', 'google_deepmind': 'Google DeepMind', 'harvey': 'Harvey',
    'github': 'GitHub', 'grab': 'Grab', 'doordash': 'DoorDash', 'dropbox': 'Dropbox',
    'elastic': 'Elastic', 'delivery_hero': 'Delivery Hero', 'deliveryhero': 'Delivery Hero',
    'databricks': 'Databricks', 'doctolib': 'Doctolib', 'coinbase': 'Coinbase',
    'anthropic': 'Anthropic', 'amazon': 'Amazon', 'amazon_finance': 'Amazon (Finance)',
    'amazon_health_services': 'Amazon (Health Services)', 'accenture': 'Accenture',
    'abbvie': 'AbbVie', 'airbnb': 'Airbnb', 'airtable': 'Airtable', 'box': 'Box',
    'clario': 'Clario', 'cognito': 'Cognition', 'credal': 'Credal', 'ellipsis': 'Ellipsis',
    'faire': 'Faire', 'floqast2': 'FloQast', 'healio2': 'Healio', 'hex2': 'Hex',
    'indeed': 'Indeed', 'john_snow_labs': 'John Snow Labs', 'kimi': 'Kimi (Moonshot AI)',
    'langchain': 'LangChain', 'langfuse': 'Langfuse', 'leboncoin': 'leboncoin',
    'lemonade': 'Lemonade', 'lorikeet2': 'Lorikeet', 'lubu_labs2': 'Lubu Labs',
    'maia2': 'Maia', 'nubank2': 'Nubank', 'outropy': 'Outropy', 'payfit': 'PayFit',
    'postman2': 'Postman', 'sakana2': 'Sakana AI', 'sierra2': 'Sierra', 'skai2': 'Skai',
    'swiggy2': 'Swiggy', 'vimeo2': 'Vimeo', 'wex2': 'WEX', 'wordsmith2': 'Wordsmith',
    'writer2': 'Writer', 'zencity2': 'ZenCity', 'zoom2': 'Zoom', 'wix2': 'Wix',
    'santa': 'Santa', 'santalucia': 'Santalucía Seguros', 'new_computer2': 'New Computer',
}

SIZE = {  # rough headcount band; 'S' <50, 'M' 50-500, 'L' 500-5000, 'XL' >5000
    'S': ['activeloop','agmatix','ai21','aimpoint_digital','airia','aitropos','anomalo','arklex','articul8','asterrave','athena_intelligence','axonious','beams','benchsci','bolbeck','braintrust','cambrium','captide','chaos_labs','circuitry.ai','cleric','clickforce','climatealigned','clipping','composo','contextual','contextual_ai','coveo','danswer','dataherald','dataworkz','delphi','digits','dust','earmark','ema','entelligence','esgpedia','espark','explai','faber_labs','femmflo','fiddler','floqast','ghostwriter','gradient_labs','guardoc','handmade.com','hansard','honeycomb','hornet','humanloop','idealo','idinsight','invento_robotics','kapa.ai','kentauros_ai','kepler','kilo','komodor','lease_end','legora','lexbe','lexmed','listenlabs','loka','lorikeet','lubu_labs','malt','mark43','merantix','mixedbread','mixedbread_ai','mowie','narrateai','needl.ai','neople','new_computer','ninth_wave','nova_escola','octus','opendev','opengpa','openpipe','orbital','outropy','patho_ai','patronus_ai','personize.ai','petercat.ai','popsa','predictionguard','prolego','propel','prophero','pulsemcp','rasgo','reducto','reforge','ringg','riskspan','rox','sakana','shortwave','showme','skai','smith.ai','snorkel','superlinked','tabs','taralli','tastewise','teads','tendos_ai','toqan','totogi','tpconnects','trinity','turbopuffer','unblocked','unify','varick_agents','vectorize','vellum','vira_health','wakam','whyhow','wobby','wordsmith','xelix','xomnia','your360','zencity','zenity','42q','apoidea_group','bayezian_limited','build_great_ai','edsdev','fuzzy_labs','gardenia_technologies','vxceed','mary_technology','maven_clinic','flo_health','daisy_health','healio','medable','natera','cognition','devin','factory','factory.ai','cline','codeium','windsurf','cursor','captide','fintool','heurist_finance','linqalpha','parameta','pictet_am','q4','shipstation','smartling','sourcegraph','statista','superhuman','telus','thumbtack','tiger_data','trainline','untold_studios','upwork','vespa','weaviate','wesco','wex','whoop','wood_mackenzie','yelp','lendingtree','lemonade','lending_club','philadelphia_union','mbc_shahid','insurancedekho','razorpay','honeybook','gong','clari','checkr','brex','bunq','altruist','ripple','earmark','lubu_labs','loka','insurancedekho'],
    'XL': ['microsoft','google','google_deepmind','amazon','amazon_finance','amazon_health_services','aws','aws_(alexa)','aws_sales','meta','apple','nvidia','openai','anthropic','salesforce','oracle','ibm','sap','accenture','deloitte','pwc','pricewaterhousecooper_/_pwc','kpmg','ey','capgemini','cognizant','infosys','infosys_topaz','wipro','wipro_pari','tcs','hcl','dxc','globant','thoughtworks','quantumblack','alibaba','alipay','rakuten','samsung','lg_u+','ericsson','deutsche_telekom','british_telecom','bt','swisscom','telus','toyota','ford','volvo','bosch','hitachi','fujitsu','philips','hp','hpe_zerto','cisco','splunk','servicenow','atlassian','adobe','snowflake','databricks','mongodb','elastic','couchbase','datastax','confluent','stripe','mastercard','block_(square)','j.p._morgan_chase','bny_mellon','blackrock','bridgewater','vanguard','fidelity_investments','northwestern_mutual','principal_financial','prudential','manulife','marsh_mclennan','morgan_stanley','lseg','london_stock_exchange_group','tp_icap','jefferies','us_bank','commonwealth_bank_of_australia','lloyds_banking','allianz_direct','geico','lemonade','unitedhealth','davita','providence','heineken','ikea','target','woolworths','wayfair','zalando','etsy','ebay','shopify','wix','canva','figma','miro','notion','slack','zoom','discord','linkedin','pinterest','netflix','spotify','uber','lyft','lyft2','airbnb','doordash','instacart','grab','swiggy','delivery_hero','deliveryhero','mercadolibre','mercado_libre','coupang','booking','booking.com','booking.com','expedia','tripadvisor','monday','monday.com','hubspot','zapier','postman','github','vercel','replit','rippling','ramp','intuit','adp','workday','cbre','grainger','georgia-pacific','trane','electrolux','georgia_pacific','bayer','novartis','astrazeneca','moderna','abbvie','tyson_foods','grainger','georgia-pacific','rio_tinto','rhi_magnesita','schneider_electric','siemens','osram','halliburton','omv','tokyo_electron','jabil','apollo_tyres','syngenta','indegene','hdi','providence','sword_health','johns_hopkins','harvard','nubank','wealthsimple','paypay','payu','booking','woolworths','target','wayfair','carrefour','santander','marsh_mclennan','cbre','grainger','trane','georgia-pacific','georgia_pacific'],
}

def display(slug):
    if slug in DISPLAY and DISPLAY[slug]:
        return DISPLAY[slug]
    if slug in DISPLAY:
        return None
    return slug.replace('_', ' ').title().replace('Ai', 'AI').replace('Genaiic', 'GenAIIC')

def size_of(slug):
    for band in ('XL', 'S'):
        if slug in SIZE[band]:
            return band
    return 'M'

agg = defaultdict(lambda: {'n': 0, 'uses': [], 'industry': None, 'year': None, 'url': None, 'countries': []})
for x in rows:
    if not is_rag(x):
        continue
    c = (x['company'] or '').strip().lower()
    if not c or MULTI.search(c) or c in DROP:
        continue
    a = agg[c]
    a['n'] += 1
    if len(a['uses']) < 2:
        s = (x['short_summary'] or '').split('. ')
        a['uses'].append(s[0].rstrip('.') + '.')
    if not a['industry']:
        a['industry'] = x['industry']
    if not a['url']:
        a['url'] = x['webflow_url']
    a['year'] = max(a['year'] or 0, int(x['year'] or 0))

print('companies kept:', len(agg))

HQ = {}
try:
    HQ = json.load(open('hq.json'))
except Exception:
    pass

out = []
for slug, a in agg.items():
    name = display(slug)
    if not name:
        continue
    out.append({'company': name, 'slug': slug, 'hq': HQ.get(slug, ''), 'size': size_of(slug),
                'industry': a['industry'], 'years': a['year'], 'n': a['n'],
                'use': ' '.join(a['uses']), 'url': a['url']})
# merge duplicates that ended up with the same display name
merged = {}
for r in out:
    k = r['company'].lower()
    if k in merged:
        m = merged[k]
        m['n'] += r['n']
        m['years'] = max(m['years'], r['years'])
        if r['use'] and r['use'] not in m['use']:
            m['use'] = (m['use'] + ' ' + r['use'])[:600]
    else:
        merged[k] = r
out = list(merged.values())
out.sort(key=lambda r: (r['company'].lower()))
json.dump(out, open('companies.json', 'w'), indent=1)
print(len(out))
print(sum(1 for r in out if r['size'] == 'S'), 'small')
