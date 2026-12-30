/* Your memories. This is the only file you need to edit.
 *
 * at          longitude, latitude
 * picture     the front of the postcard: img/postcards/<id>.png, 128 x 96 pixels (upright: 96 x 128)
 * text        what is written on the back
 * date        puts the postcards in order and dates the passport stamp; the postcard itself does not show it.
 *             Leave it empty ("") when you don't know it: those postcards come first
 * photo       optional: the original photo, shown by the "See the photo" button
 * focus       optional: which part a small preview shows, 0 to 1 from the left and from the top
 *
 * A country listed under "countries" lights up on the map, gets a flag and a passport stamp.
 * As soon as it has a postcard, its landmark takes the place of the flag.
 */
window.MEMORIES = {
  name: "Rajmi", // written in the passport
  home: { country: "Hungary", name: { en: "Hungary", hu: "Magyarország" }, at: [19.7, 46.95] },

  countries: [
    { id: "iceland", map: "Iceland", name: { en: "Iceland", hu: "Izland" }, at: [-20.5, 64.55] },
    { id: "portugal", map: "Portugal", name: { en: "Portugal", hu: "Portugália" }, at: [-8.1, 40] },
    { id: "spain", map: "Spain", name: { en: "Spain", hu: "Spanyolország" }, at: [-3.7, 40.4] },
    { id: "uk", map: "United Kingdom", name: { en: "United Kingdom", hu: "Egyesült Királyság" }, at: [-0.5, 51.4] },
    { id: "france", map: "France", name: { en: "France", hu: "Franciaország" }, at: [2.35, 48.7] },
    { id: "netherlands", map: "Netherlands", name: { en: "Netherlands", hu: "Hollandia" }, at: [4.9, 52.3] },
    { id: "germany", map: "Germany", name: { en: "Germany", hu: "Németország" }, at: [10.75, 47.4] },
    { id: "sweden", map: "Sweden", name: { en: "Sweden", hu: "Svédország" }, at: [18.9, 59.2] },
    { id: "poland", map: "Poland", name: { en: "Poland", hu: "Lengyelország" }, at: [20, 52] },
    { id: "czechia", map: "Czechia", name: { en: "Czechia", hu: "Csehország" }, at: [14.42, 50.05] },
    { id: "slovakia", map: "Slovakia", name: { en: "Slovakia", hu: "Szlovákia" }, at: [17.7, 48.72] },
    { id: "austria", map: "Austria", name: { en: "Austria", hu: "Ausztria" }, at: [15.6, 48.25] },
    { id: "slovenia", map: "Slovenia", name: { en: "Slovenia", hu: "Szlovénia" }, at: [14.8, 46.08] },
    { id: "croatia", map: "Croatia", name: { en: "Croatia", hu: "Horvátország" }, at: [16.6, 43.75] },
    { id: "romania", map: "Romania", name: { en: "Romania", hu: "Románia" }, at: [25.3, 45.95] },
    { id: "italy", map: "Italy", name: { en: "Italy", hu: "Olaszország" }, at: [12.6, 42.7] },
    { id: "malta", map: "Malta", name: { en: "Malta", hu: "Málta" }, at: [14.45, 35.95] },
    { id: "greece", map: "Greece", name: { en: "Greece", hu: "Görögország" }, at: [24.9, 35.2] },
    { id: "tunisia", map: "Tunisia", name: { en: "Tunisia", hu: "Tunézia" }, at: [9.4, 34.9] },
    { id: "turkey", map: "Turkey", name: { en: "Turkey", hu: "Törökország" }, at: [32, 39.6] },
    { id: "uae", map: "United Arab Emirates", name: { en: "United Arab Emirates", hu: "Egyesült Arab Emírségek" }, at: [52.2, 23.6] },
  ],

  /* Landmarks on the map. Several postcards can share one. */
  landmarks: [
    { id: "tunisia-coast", country: "tunisia", sprite: "caleche", name: { en: "Tunisia", hu: "Tunézia" }, at: [9.9, 35.2] },
    { id: "crete", country: "greece", sprite: "crete", name: { en: "Crete", hu: "Kréta" }, at: [24.9, 35.2] },
    { id: "amsterdam", country: "netherlands", sprite: "amsterdam", name: { en: "Amsterdam", hu: "Amszterdam" }, at: [4.9, 52.3] },
    { id: "paris", country: "france", sprite: "paris", name: { en: "Paris", hu: "Párizs" }, at: [2.35, 48.7] },
    { id: "prague", country: "czechia", sprite: "prague", name: { en: "Prague", hu: "Prága" }, at: [14.42, 50.05] },
    { id: "linkoping", country: "sweden", sprite: "crayfish", name: { en: "Linköping", hu: "Linköping" }, at: [15.64, 58.3] },
    { id: "stockholm", country: "sweden", sprite: "vasa", name: { en: "Stockholm", hu: "Stockholm" }, at: [18.9, 59.2] },
    { id: "tenerife", country: "spain", sprite: "tenerife", name: { en: "Tenerife", hu: "Tenerife" }, at: [-16.55, 28.2] },
    { id: "london", country: "uk", sprite: "london", name: { en: "London", hu: "London" }, at: [-0.5, 51.4] },
    { id: "portofino", country: "italy", sprite: "portofino", name: { en: "Portofino", hu: "Portofino" }, at: [8.7, 45.2] },
    { id: "ibiza", country: "spain", sprite: "ibiza", name: { en: "Ibiza", hu: "Ibiza" }, at: [1.4, 39.5] },
    { id: "abu-dhabi", country: "uae", sprite: "mosque", name: { en: "Abu Dhabi", hu: "Abu-Dzabi" }, at: [52.2, 23.6] },
    { id: "dubai", country: "uae", sprite: "dubai", name: { en: "Dubai", hu: "Dubaj" }, at: [55.2, 25.1] },
    { id: "reynisfjara", country: "iceland", sprite: "basalt", name: { en: "Reynisfjara", hu: "Reynisfjara" }, at: [-19.8, 63.95] },
    { id: "bari", country: "italy", sprite: "bari", name: { en: "Bari", hu: "Bari" }, at: [16.6, 41.1] },
    { id: "lower-austria", country: "austria", sprite: "hohewand", name: { en: "Lower Austria", hu: "Alsó-Ausztria" }, at: [15.3, 47.9] },
    { id: "orava", country: "slovakia", sprite: "orava", name: { en: "Orava Castle", hu: "Árva vára" }, at: [18.8, 48.8] },
    { id: "krakow", country: "poland", sprite: "krakow", name: { en: "Kraków", hu: "Krakkó" }, at: [21.2, 51.2] },
    { id: "neuschwanstein", country: "germany", sprite: "castle", name: { en: "Neuschwanstein", hu: "Neuschwanstein" }, at: [10.75, 47.4] },
  ],

  postcards: [
    {
      id: "tunisia-carriage", landmark: "tunisia-coast", date: "", upright: false, photo: "photos/tunisia-carriage.jpg",
      place: { en: "Carriage ride, Tunisia", hu: "Lovaskocsi, Tunézia" },
      text: { en: "Up on the driver's seat, in a very big hat.", hu: "Fent a bakon, egy hatalmas kalapban." },
      alt: { en: "A boy in a straw hat on the driver's seat of a red horse carriage", hu: "Szalmakalapos fiú egy piros lovaskocsi bakján" },
    },
    {
      id: "tunisia-dolphin", landmark: "tunisia-coast", date: "", upright: true, photo: "photos/tunisia-dolphin.jpg", focus: [0.5, 0.6],
      place: { en: "Stone dolphin, Tunisia", hu: "Kődelfin, Tunézia" },
      text: { en: "My sister, me and a very big dolphin.", hu: "A tesóm, én és egy hatalmas delfin." },
      alt: { en: "Two children in sun hats next to a tall stone dolphin", hu: "Két kalapos gyerek egy magas kődelfin mellett" },
    },
    {
      id: "tunisia-palm", landmark: "tunisia-coast", date: "", upright: false, photo: "photos/tunisia-palm.jpg",
      place: { en: "Big palm, Tunisia", hu: "Nagy pálma, Tunézia" },
      text: { en: "Ladies and gentlemen: a palm tree.", hu: "Hölgyeim és uraim: a pálmafa." },
      alt: { en: "A boy showing off a big palm tree near the beach", hu: "Egy fiú büszkén mutat egy nagy pálmára a tengerpart közelében" },
    },
    {
      id: "crete-sunset", landmark: "crete", date: "2022-06-28", upright: false, photo: "photos/crete-sunset.jpg",
      place: { en: "Sissi, Crete", hu: "Sissi, Kréta" },
      text: { en: "Twenty past eight, and the sun almost in the sea.", hu: "Negyed kilenc múlt, a nap mindjárt a tengerbe ér." },
      alt: { en: "Sunset over the sea, with rocks along the shore", hu: "Naplemente a tenger felett, sziklás parttal" },
    },
    {
      id: "spinalonga", landmark: "crete", date: "2022-06-30", upright: true, photo: "photos/spinalonga.jpg", focus: [0.5, 0.72],
      place: { en: "Spinalonga, Crete", hu: "Spinalonga, Kréta" },
      text: { en: "A bright yellow doorway on the island of Spinalonga.", hu: "Egy élénksárga ajtó Spinalonga szigetén." },
      alt: { en: "A yellow doorway in an old stone house", hu: "Sárga ajtókeret egy régi kőházban" },
    },
    {
      id: "lasithi", landmark: "crete", date: "2022-07-02", upright: false, photo: "photos/lasithi.jpg",
      place: { en: "Lasithi, Crete", hu: "Lasíthi, Kréta" },
      text: { en: "800 metres up, with a lake far below.", hu: "800 méter magasan, lent a mélyben egy tó." },
      alt: { en: "Thumbs up above green hills and a small lake", hu: "Feltartott hüvelykujj, mögötte zöld hegyek és egy kis tó" },
    },
    {
      id: "amsterdam", landmark: "amsterdam", date: "2022-07-16", upright: true, photo: "photos/amsterdam.jpg", focus: [0.5, 0.62],
      place: { en: "Amsterdam, Netherlands", hu: "Amszterdam, Hollandia" },
      text: { en: "A narrow street at a quarter to eleven at night.", hu: "Egy szűk utca, este háromnegyed tizenegykor." },
      alt: { en: "A narrow brick street at night under a deep blue sky", hu: "Szűk téglás utca éjjel, mélykék ég alatt" },
    },
    {
      id: "paris", landmark: "paris", date: "2023-01-14", upright: true, photo: "photos/paris.jpg", focus: [0.5, 0.28],
      place: { en: "Paris, France", hu: "Párizs, Franciaország" },
      text: { en: "The Panthéon in the rain.", hu: "A Panthéon esőben." },
      alt: { en: "A wet street leading to the dome of the Panthéon", hu: "Esős utca, a végén a Panthéon kupolája" },
    },
    {
      id: "prague", landmark: "prague", date: "2023-07-02", upright: true, photo: "photos/prague.jpg", focus: [0.5, 0.52],
      place: { en: "Prague, Czechia", hu: "Prága, Csehország" },
      text: { en: "By the river, right next to Charles Bridge.", hu: "A folyóparton, közvetlenül a Károly híd mellett." },
      alt: { en: "The river in Prague with Charles Bridge under a blue sky", hu: "A folyó Prágában a Károly híddal, kék ég alatt" },
    },
    {
      id: "illusion-museum", landmark: "prague", date: "2023-07-02", upright: true, photo: "photos/illusion-museum.jpg", focus: [0.5, 0.5],
      place: { en: "Illusion museum, Prague", hu: "Illúziómúzeum, Prága" },
      text: { en: "Knighted by a painting.", hu: "Lovaggá ütött egy festmény." },
      alt: { en: "Kneeling under a sword that reaches out of a painting", hu: "Térdelve egy kard alatt, amely kilóg a festményből" },
    },
    {
      id: "linkoping", landmark: "linkoping", date: "2023-07-25", upright: true, photo: "photos/linkoping.jpg", focus: [0.5, 0.36],
      place: { en: "Linköping, Sweden", hu: "Linköping, Svédország" },
      text: { en: "A crayfish party, paper hat included.", hu: "Rákparti, papírcsákóval." },
      alt: { en: "A paper hat and a plate of crayfish on a summer evening", hu: "Papírcsákó és egy tányér rák egy nyári estén" },
    },
    {
      id: "stockholm", landmark: "stockholm", date: "2023-07-28", upright: true, photo: "photos/stockholm.jpg", focus: [0.5, 0.42],
      place: { en: "Stockholm, Sweden", hu: "Stockholm, Svédország" },
      text: { en: "The Vasa. A whole warship, indoors.", hu: "A Vasa. Egy egész hadihajó, fedél alatt." },
      alt: { en: "The carved wooden stern of the warship Vasa", hu: "A Vasa hadihajó faragott fa tatja" },
    },
    {
      id: "tenerife", landmark: "tenerife", date: "2024-01-26", upright: false, photo: "photos/tenerife.jpg",
      place: { en: "Tenerife, Spain", hu: "Tenerife, Spanyolország" },
      text: { en: "Palm trees and red flowers along the road.", hu: "Pálmák és piros virágok az út mentén." },
      alt: { en: "A road lined with palm trees and red flowers", hu: "Pálmafás út piros virágokkal" },
    },
    {
      id: "london", landmark: "london", date: "2024-04-23", upright: false, photo: "photos/london.jpg",
      place: { en: "London, United Kingdom", hu: "London, Egyesült Királyság" },
      text: { en: "Glass towers, old brick and a red bus.", hu: "Üvegtornyok, régi téglaházak és egy piros busz." },
      alt: { en: "A city street with glass towers and a red bus", hu: "Városi utca üvegtornyokkal és egy piros busszal" },
    },
    {
      id: "cruise", landmark: "cruise", date: "2024-06-24", upright: false,
      place: { en: "MSC Musica, Mediterranean Sea", hu: "MSC Musica, Földközi-tenger" },
      text: {
        en: "Rome, Genoa, Cannes, Barcelona, Ibiza, a day at sea, Cagliari, and back to Rome.",
        hu: "Róma, Genova, Cannes, Barcelona, Ibiza, egy nap a tengeren, Cagliari, és vissza Rómába.",
      },
      alt: { en: "A cruise ship at sunset, drawn in pixels", hu: "Óceánjáró naplementében, pixelekből rajzolva" },
    },
    {
      id: "portofino", landmark: "portofino", date: "2024-06-25", upright: false, photo: "photos/portofino.jpg",
      place: { en: "Portofino, Italy", hu: "Portofino, Olaszország" },
      text: { en: "Painted houses, and a yacht parked in front.", hu: "Színes házak, előttük egy jacht parkol." },
      alt: { en: "The harbour of Portofino with coloured houses and a white yacht", hu: "Portofino kikötője színes házakkal és egy fehér jachttal" },
    },
    {
      id: "santa-margherita", landmark: "portofino", date: "2024-06-25", upright: true, photo: "photos/santa-margherita.jpg", focus: [0.5, 0.8],
      place: { en: "Santa Margherita, Italy", hu: "Santa Margherita, Olaszország" },
      text: { en: "Sunglasses on, clouds or not.", hu: "Napszemüveg felhős időben is." },
      alt: { en: "An Italian street with orange and yellow houses", hu: "Olasz utca narancssárga és sárga házakkal" },
    },
    {
      id: "photo-night", landmark: "cruise", date: "2024-06-25", upright: true, photo: "photos/photo-night.jpg", focus: [0.5, 0.34],
      place: { en: "Photo night, MSC Musica", hu: "Fotózás, MSC Musica" },
      text: { en: "The beach was printed on a curtain.", hu: "A tengerpart egy vászonra volt nyomtatva." },
      alt: { en: "One foot on a suitcase in front of a printed beach, a photographer at work", hu: "Fél lábbal egy bőröndön, egy nyomtatott tengerpart előtt, munkában a fotós" },
    },
    {
      id: "sa-caleta", landmark: "ibiza", date: "2024-06-28", upright: true, photo: "photos/sa-caleta.jpg", focus: [0.5, 0.8],
      place: { en: "Sa Caleta, Ibiza", hu: "Sa Caleta, Ibiza" },
      text: { en: "With my sister on the red rocks.", hu: "A tesómmal a vörös sziklákon." },
      alt: { en: "Two people on a red cliff above a grey sea", hu: "Ketten egy vörös sziklaparton, mögöttük a szürke tenger" },
    },
    {
      id: "es-cubells", landmark: "ibiza", date: "2024-06-28", upright: true, photo: "photos/es-cubells.jpg", focus: [0.5, 0.88],
      place: { en: "Es Cubells, Ibiza", hu: "Es Cubells, Ibiza" },
      text: { en: "My sister, me and the whole bay.", hu: "A tesóm, én és az egész öböl." },
      alt: { en: "Two people on a stone wall above a bay with cliffs", hu: "Ketten egy kőfalon, alattuk sziklás öböl" },
    },
    {
      id: "gala-night", landmark: "cruise", date: "2024-06-29", upright: true, photo: "photos/gala-night.jpg", focus: [0.5, 0.86],
      place: { en: "Gala night, MSC Musica", hu: "Gálaest, MSC Musica" },
      text: { en: "Black tie, somewhere between Ibiza and Sardinia.", hu: "Szmokingban, valahol Ibiza és Szardínia között." },
      alt: { en: "A dinner jacket on deck at dusk, the sea behind", hu: "Szmokingban a fedélzeten alkonyatkor, mögötte a tenger" },
    },
    {
      id: "reynisfjara", landmark: "reynisfjara", date: "2025-03-09", upright: false, photo: "photos/reynisfjara.jpg",
      place: { en: "Reynisfjara, Iceland", hu: "Reynisfjara, Izland" },
      text: { en: "Black sand, basalt columns and two thumbs up.", hu: "Fekete homok, bazaltoszlopok és két feltartott hüvelykujj." },
      alt: { en: "Two thumbs up on a black beach in front of a basalt cliff", hu: "Két feltartott hüvelykujj egy fekete tengerparton, mögötte bazaltszikla" },
    },
    {
      id: "etihad-towers", landmark: "abu-dhabi", date: "2026-01-29", upright: true, photo: "photos/etihad-towers.jpg", focus: [0.5, 0.8],
      place: { en: "Etihad Towers, Abu Dhabi", hu: "Etihad Towers, Abu-Dzabi" },
      text: { en: "My sister and I, and the towers behind us.", hu: "A tesómmal, mögöttünk a tornyok." },
      alt: { en: "Two people in front of tall blue glass towers", hu: "Ketten magas, kék üvegtornyok előtt" },
    },
    {
      id: "emirates-palace", landmark: "abu-dhabi", date: "2026-01-29", upright: true, photo: "photos/emirates-palace.jpg", focus: [0.5, 0.82],
      place: { en: "Emirates Palace, Abu Dhabi", hu: "Emirates Palace, Abu-Dzabi" },
      text: { en: "A hotel that thinks it is a palace.", hu: "Egy szálloda, ami palotának hiszi magát." },
      alt: { en: "Two people by a carved red balustrade, a palace in the sun behind", hu: "Ketten egy faragott vörös korlátnál, mögöttük napfényben egy palota" },
    },
    {
      id: "grand-mosque", landmark: "abu-dhabi", date: "2026-01-29", upright: true, photo: "photos/grand-mosque.jpg", focus: [0.5, 0.8],
      place: { en: "Grand Mosque, Abu Dhabi", hu: "Nagymecset, Abu-Dzabi" },
      text: { en: "The Sheikh Zayed Grand Mosque, all white marble and gold.", hu: "A Sejk Zayed nagymecset, csupa fehér márvány és arany." },
      alt: { en: "White domes and arches of the Sheikh Zayed Grand Mosque above a pool", hu: "A Sejk Zayed nagymecset fehér kupolái és árkádjai egy medence felett" },
    },
    {
      id: "burj-khalifa", landmark: "dubai", date: "2026-01-31", upright: true, photo: "photos/burj-khalifa.jpg", focus: [0.5, 0.82],
      place: { en: "Burj Khalifa, Dubai", hu: "Burj Khalifa, Dubaj" },
      text: { en: "The whole city, seen from the tallest building in the world.", hu: "Az egész város, a világ legmagasabb épületéből." },
      alt: { en: "Dubai from high up, behind glass", hu: "Dubaj a magasból, üvegfal mögül" },
    },
    {
      id: "museum-of-the-future", landmark: "dubai", date: "2026-02-01", upright: true, photo: "photos/museum-of-the-future.jpg", focus: [0.5, 0.72],
      place: { en: "Museum of the Future, Dubai", hu: "A Jövő Múzeuma, Dubaj" },
      text: { en: "Leaning back on the future.", hu: "A jövőnek támaszkodva." },
      alt: { en: "Leaning on a rail on a silver terrace, the skyline of Dubai behind", hu: "Egy ezüst terasz korlátjának dőlve, mögötte Dubaj felhőkarcolói" },
    },
    {
      id: "al-badayer", landmark: "dubai", date: "2026-02-03", upright: true, photo: "photos/al-badayer.jpg", focus: [0.5, 0.8],
      place: { en: "Al Badayer, Sharjah", hu: "Al Badayer, Sardzsa" },
      text: { en: "Red sand all the way to the horizon.", hu: "Vörös homok egészen a horizontig." },
      alt: { en: "Seen from behind, sitting on a dune in a red and white headscarf", hu: "Hátulról, egy homokdűnén ülve, piros-fehér kendőben" },
    },
    {
      id: "bari", landmark: "bari", date: "2026-06-17", upright: true, photo: "photos/bari.jpg", focus: [0.5, 0.8],
      place: { en: "Bari, Italy", hu: "Bari, Olaszország" },
      text: { en: "My sister, and the biggest hug in the old town.", hu: "A tesóm, és az óváros legnagyobb ölelése." },
      alt: { en: "Two people hugging in front of an arched door in a red wall", hu: "Ketten ölelkeznek egy vörös fal íves kapuja előtt" },
    },
    {
      id: "hohe-wand", landmark: "lower-austria", date: "2026-06-27", upright: true, photo: "photos/hohe-wand.jpg", focus: [0.5, 0.88],
      place: { en: "Hohe Wand, Austria", hu: "Hohe Wand, Ausztria" },
      text: { en: "Helmet off, thumb up.", hu: "Sisak le, hüvelykujj fel." },
      alt: { en: "A thumbs up from a rock ledge, a yellow climbing helmet beside", hu: "Feltartott hüvelykujj egy sziklapárkányról, mellette sárga mászósisak" },
    },
    {
      id: "schneeberg", landmark: "lower-austria", date: "2026-07-18", upright: true, photo: "photos/schneeberg.jpg", focus: [0.5, 0.7],
      place: { en: "Schneeberg, Austria", hu: "Schneeberg, Ausztria" },
      text: { en: "1,400 metres up, and the sky was showing off.", hu: "1400 méter magasan, és az ég is kitett magáért." },
      alt: { en: "Standing between dark rocks under a huge cloudy sky", hu: "Sötét sziklák között állva, hatalmas felhős ég alatt" },
    },
    {
      id: "orava", landmark: "orava", date: "2026-09-25", upright: true, photo: "photos/orava.jpg", focus: [0.5, 0.7],
      place: { en: "Orava Castle, Slovakia", hu: "Árva vára, Szlovákia" },
      text: { en: "Four friends and one stone pine cone.", hu: "Négy barát és egy kőből faragott fenyőtoboz." },
      alt: { en: "Four friends on stone steps below Orava Castle", hu: "Négy barát egy kőlépcsőn, Árva vára alatt" },
    },
    {
      id: "krakow", landmark: "krakow", date: "2026-09-27", upright: false, photo: "photos/krakow.jpg",
      place: { en: "Kraków, Poland", hu: "Krakkó, Lengyelország" },
      text: { en: "The four of us in front of St. Mary's Basilica.", hu: "Négyen a Mária-templom előtt." },
      alt: { en: "Four friends arm in arm in front of St. Mary's Basilica", hu: "Négy barát összekapaszkodva a Mária-templom előtt" },
    },
    {
      id: "neuschwanstein", landmark: "neuschwanstein", date: "2026-12-12", upright: true, photo: "photos/neuschwanstein.jpg", focus: [0.5, 0.08],
      place: { en: "Neuschwanstein, Germany", hu: "Neuschwanstein, Németország" },
      text: { en: "Neuschwanstein, white on white.", hu: "Neuschwanstein, fehéren a fehérben." },
      alt: { en: "Neuschwanstein castle above a snowy path", hu: "A neuschwansteini kastély egy havas út felett" },
    },
  ],

  /* The cruise: one stop per day. "at" is the town, "ship" where the ship lies, "via" the points it passes on the way there. */
  cruise: {
    id: "cruise", name: "MSC Musica", from: "2024-06-24",
    stops: [
      { name: { en: "Civitavecchia (Rome)", hu: "Civitavecchia (Róma)" }, at: [11.9, 42.1], ship: [11.1, 41.55] },
      { name: { en: "Genoa", hu: "Genova" }, at: [8.93, 44.4], ship: [8.85, 43.6], via: [[10.55, 42.1], [10.1, 42.7], [9.8, 43.2]] },
      { name: { en: "Cannes", hu: "Cannes" }, at: [7.02, 43.55], ship: [7.1, 42.85], via: [[8.1, 43.2]] },
      { name: { en: "Barcelona", hu: "Barcelona" }, at: [2.17, 41.38], ship: [3.3, 40.85], via: [[5.6, 42.2], [4.4, 41.6]] },
      { name: { en: "Ibiza", hu: "Ibiza" }, at: [1.44, 38.95], ship: [1.3, 38.2], via: [[2, 40.2], [0.9, 39.4], [0.7, 38.7]] },
      { name: { en: "At sea", hu: "Tengeren" }, at: [5.2, 37.95], sea: true, via: [[2.6, 38], [4, 37.85]] },
      { name: { en: "Cagliari", hu: "Cagliari" }, at: [9.12, 39.2], ship: [9.2, 38.35], via: [[7, 38]] },
      { name: { en: "Civitavecchia (Rome)", hu: "Civitavecchia (Róma)" }, at: [11.9, 42.1], ship: [11.1, 41.55], via: [[10.2, 38.9], [10.6, 40.2]] },
    ],
    stamps: ["italy"], // countries whose passport stamp carries the date of the cruise
  },
};
