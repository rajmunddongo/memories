/* Your memories. This is the only file you need to edit.
 *
 * at          longitude, latitude
 * picture     the front of the postcard: img/postcards/<id>.png, 128 x 96 pixels (upright: 96 x 128)
 * text        what is written on the back. Leave it empty and the postcard is just its picture, with nothing to turn over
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
  season: "", // empty: the map follows the date. "winter", "spring", "summer" or "autumn": it stays there
  /* The house stands for the whole country, so it is drawn right in the middle of it. That is not where we live. */
  home: { country: "Hungary", name: { en: "Hungary", hu: "Magyarország" }, at: [19.5, 47.16] },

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
    { id: "lower-austria", country: "austria", sprite: "peak", name: { en: "Lower Austria", hu: "Alsó-Ausztria" }, at: [15.7, 48.15] },
    { id: "murau", country: "austria", sprite: "piste", name: { en: "Murau", hu: "Murau" }, at: [13.62, 48.57] }, // the skiers belong to winter, see js/seasons.js
    { id: "orava", country: "slovakia", sprite: "orava", name: { en: "Orava Castle", hu: "Árva vára" }, at: [18.8, 48.8] },
    { id: "krakow", country: "poland", sprite: "krakow", name: { en: "Kraków", hu: "Krakkó" }, at: [21.2, 51.2] },
    { id: "neuschwanstein", country: "germany", sprite: "castle", name: { en: "Neuschwanstein", hu: "Neuschwanstein" }, at: [10.75, 47.4] },
    { id: "berlin", country: "germany", sprite: "brandenburg", name: { en: "Berlin", hu: "Berlin" }, at: [13.4, 52.4] },
  ],

  postcards: [
    {
      id: "tunisia-carriage", landmark: "tunisia-coast", date: "", upright: false, photo: "photos/tunisia-carriage.jpg",
      place: { en: "Carriage ride, Tunisia", hu: "Lovaskocsi, Tunézia" },
      text: { en: "My first job as a driver: one horse, no licence.", hu: "Az első sofőrállásom: egy ló, nulla jogosítvány." },
      alt: { en: "Rajmi as a boy in a straw hat, driving a red horse carriage", hu: "Rajmi gyerekként, szalmakalapban, egy piros lovaskocsi bakján" },
    },
    {
      id: "tunisia-dolphin", landmark: "tunisia-coast", date: "", upright: true, photo: "photos/tunisia-dolphin.jpg", focus: [0.5, 0.6],
      place: { en: "Stone dolphin, Tunisia", hu: "Kődelfin, Tunézia" },
      text: { en: "My sister, me and a stone dolphin. Guess who was born to pose.", hu: "A tesóm, én és egy kődelfin. Na, melyikünk született modellnek?" },
      alt: { en: "Rajmi and his sister as children, in sun hats beside a tall stone dolphin", hu: "Rajmi és a testvére gyerekként, kalapban, egy magas kődelfin mellett" },
    },
    {
      id: "tunisia-palm", landmark: "tunisia-coast", date: "", upright: false, photo: "photos/tunisia-palm.jpg",
      place: { en: "Big palm, Tunisia", hu: "Nagy pálma, Tunézia" },
      text: { en: "Ladies and gentlemen, on your right you can see a palm tree.", hu: "Hölgyeim és uraim, a jobb oldalon egy pálmafát láthatnak." },
      alt: { en: "Rajmi as a boy, presenting a big palm tree near the beach", hu: "Rajmi gyerekként egy nagy pálmafát mutat be a tengerpart közelében" },
    },
    {
      id: "crete-sunset", landmark: "crete", date: "2022-06-28", upright: false, photo: "photos/crete-sunset.jpg",
      place: { en: "Sissi, Crete", hu: "Sissi, Kréta" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi on the rocks by the sea at sunset", hu: "Rajmi a tengerparti sziklákon, naplementekor" },
    },
    {
      id: "spinalonga", landmark: "crete", date: "2022-06-30", upright: true, photo: "photos/spinalonga.jpg", focus: [0.5, 0.72],
      place: { en: "Spinalonga, Crete", hu: "Spinalonga, Kréta" },
      text: { en: "I saw a bright yellow door. I had no choice.", hu: "Megláttam egy élénksárga ajtót. Nem volt más választásom." },
      alt: { en: "Rajmi in a white cap, standing in a bright yellow doorway", hu: "Rajmi fehér sapkában egy élénksárga ajtóban" },
    },
    {
      id: "lasithi", landmark: "crete", date: "2022-07-02", upright: false, photo: "photos/lasithi.jpg",
      place: { en: "Lasithi, Crete", hu: "Lasithi, Kréta" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi in a red flowered shirt giving a thumbs up, green hills and a small lake below", hu: "Rajmi piros virágos ingben, feltartott hüvelykujjal, mögötte zöld hegyek és egy kis tó" },
    },
    {
      id: "amsterdam", landmark: "amsterdam", date: "2022-07-16", upright: true, photo: "photos/amsterdam.jpg", focus: [0.5, 0.62],
      place: { en: "Amsterdam, Netherlands", hu: "Amszterdam, Hollandia" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi in a narrow street at night, under a deep blue sky", hu: "Rajmi éjszaka egy szűk utcában, mélykék ég alatt" },
    },
    {
      id: "paris", landmark: "paris", date: "2023-01-14", upright: true, photo: "photos/paris.jpg", focus: [0.5, 0.28],
      place: { en: "Paris, France", hu: "Párizs, Franciaország" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi in a dark coat on a wet street, the dome of the Panthéon behind him", hu: "Rajmi sötét kabátban egy esős utcán, mögötte a Panthéon kupolája" },
    },
    {
      id: "prague", landmark: "prague", date: "2023-07-02", upright: true, photo: "photos/prague.jpg", focus: [0.5, 0.52],
      place: { en: "Prague, Czechia", hu: "Prága, Csehország" },
      text: { en: "Charles Bridge looks best when you're not standing on it.", hu: "A Károly híd akkor a legszebb, ha épp nem rajta állsz." },
      alt: { en: "Rajmi in sunglasses by the river, Charles Bridge behind him", hu: "Rajmi napszemüvegben a folyóparton, mögötte a Károly híd" },
    },
    {
      id: "illusion-museum", landmark: "prague", date: "2023-07-02", upright: true, photo: "photos/illusion-museum.jpg", focus: [0.5, 0.5],
      place: { en: "Illusion museum, Prague", hu: "Illúziómúzeum, Prága" },
      text: { en: "Walked in as Rajmi, walked out as Sir Rajmi.", hu: "Rajmiként mentem be, lovagként jöttem ki." },
      alt: { en: "Rajmi kneeling in front of a painting, a sword reaching out of it over his shoulder", hu: "Rajmi egy festmény előtt térdel, amelyből egy kard nyúlik a válla fölé" },
    },
    {
      id: "linkoping", landmark: "linkoping", date: "2023-07-25", upright: true, photo: "photos/linkoping.jpg", focus: [0.5, 0.36],
      place: { en: "Linköping, Sweden", hu: "Linköping, Svédország" },
      text: { en: "Swedish crayfish party. No hat, no crayfish.", hu: "Svéd rákparti. Csákó nélkül nem jár rák." },
      alt: { en: "Rajmi in a paper party hat at a table with a plate of crayfish", hu: "Rajmi papírcsákóban egy asztalnál, előtte egy tányér rák" },
    },
    {
      id: "stockholm", landmark: "stockholm", date: "2023-07-28", upright: true, photo: "photos/stockholm.jpg", focus: [0.5, 0.42],
      place: { en: "Stockholm, Sweden", hu: "Stockholm, Svédország" },
      text: { en: "The Vasa sailed 1,300 metres, sank, and got its own museum. Respect.", hu: "A Vasa 1300 métert hajózott, elsüllyedt, és saját múzeumot kapott. Respekt." },
      alt: { en: "The carved wooden stern of the warship Vasa", hu: "A Vasa hadihajó faragványokkal díszített tatja" },
    },
    {
      id: "tenerife", landmark: "tenerife", date: "2024-01-26", upright: false, photo: "photos/tenerife.jpg",
      place: { en: "Tenerife, Spain", hu: "Tenerife, Spanyolország" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi by a road with palm trees and red flowers", hu: "Rajmi egy út mellett, pálmákkal és piros virágokkal" },
    },
    {
      id: "london", landmark: "london", date: "2024-04-23", upright: false, photo: "photos/london.jpg",
      place: { en: "London, United Kingdom", hu: "London, Egyesült Királyság" },
      text: { en: "A red bus sneaked into my selfie. It doesn't get more London than that.", hu: "Belelógott a szelfimbe egy piros busz. Ennél londonibb már nem lehet." },
      alt: { en: "Rajmi in the city, with glass towers and a red double-decker bus", hu: "Rajmi a belvárosban, mögötte üvegtornyok és egy piros emeletes busz" },
    },
    {
      id: "cruise", landmark: "cruise", date: "2024-06-24", upright: false,
      place: { en: "MSC Musica, Mediterranean Sea", hu: "MSC Musica, Földközi-tenger" },
      text: { en: "Seven nights, six ports, and my hotel came along the whole way.", hu: "Hét éjszaka, hat kikötő, és a szálloda végig velünk jött." },
      alt: { en: "A white cruise ship at sunset", hu: "Fehér óceánjáró naplementében" },
    },
    {
      id: "portofino", landmark: "portofino", date: "2024-06-25", upright: false, photo: "photos/portofino.jpg",
      place: { en: "Portofino, Italy", hu: "Portofino, Olaszország" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi above the harbour of Portofino, coloured houses and a white yacht behind him", hu: "Rajmi a portofinói kikötő fölött, mögötte színes házak és egy fehér jacht" },
    },
    {
      id: "santa-margherita", landmark: "portofino", date: "2024-06-25", upright: true, photo: "photos/santa-margherita.jpg", focus: [0.5, 0.8],
      place: { en: "Santa Margherita, Italy", hu: "Santa Margherita, Olaszország" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi in sunglasses in an empty street of orange and yellow houses", hu: "Rajmi napszemüvegben egy üres utcában, narancssárga és sárga házak között" },
    },
    {
      id: "photo-night", landmark: "cruise", date: "2024-06-25", upright: true, photo: "photos/photo-night.jpg", focus: [0.5, 0.34],
      place: { en: "Photo night, MSC Musica", hu: "Fotós este, MSC Musica" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi with one foot on a suitcase in front of a printed beach, a photographer at work", hu: "Rajmi fél lábbal egy bőröndön, mögötte vászonra nyomtatott tengerpart, előtte egy fotós" },
    },
    {
      id: "sa-caleta", landmark: "ibiza", date: "2024-06-28", upright: true, photo: "photos/sa-caleta.jpg", focus: [0.5, 0.8],
      place: { en: "Sa Caleta, Ibiza", hu: "Sa Caleta, Ibiza" },
      text: { en: "Some things never change: my sister poses, I just stand there.", hu: "Van, ami nem változik: a tesóm pózol, én csak állok." },
      alt: { en: "Rajmi and his sister on red rocks above the sea", hu: "Rajmi és a testvére a tenger fölötti vörös sziklákon" },
    },
    {
      id: "es-cubells", landmark: "ibiza", date: "2024-06-28", upright: true, photo: "photos/es-cubells.jpg", focus: [0.5, 0.88],
      place: { en: "Es Cubells, Ibiza", hu: "Es Cubells, Ibiza" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi and his sister by a stone wall, a bay with cliffs behind them", hu: "Rajmi és a testvére egy kőfalnál, mögöttük egy sziklás öböl" },
    },
    {
      id: "gala-night", landmark: "cruise", date: "2024-06-29", upright: true, photo: "photos/gala-night.jpg", focus: [0.5, 0.86],
      place: { en: "Gala night, MSC Musica", hu: "Gálaest, MSC Musica" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi in a dinner jacket on deck, the sea at dusk behind him", hu: "Rajmi szmokingban a fedélzeten, mögötte a tenger alkonyatkor" },
    },
    {
      id: "reynisfjara", landmark: "reynisfjara", date: "2025-03-09", upright: false, photo: "photos/reynisfjara.jpg",
      place: { en: "Reynisfjara, Iceland", hu: "Reynisfjara, Izland" },
      text: { en: "Beach day, Icelandic style: hat, scarf, winter coat.", hu: "Strandolás izlandi módra: sapka, sál, télikabát." },
      alt: { en: "Rajmi with two thumbs up on a black beach, a basalt cliff behind him", hu: "Rajmi két feltartott hüvelykujjal egy fekete tengerparton, mögötte bazaltszikla" },
    },
    {
      id: "etihad-towers", landmark: "abu-dhabi", date: "2026-01-29", upright: true, photo: "photos/etihad-towers.jpg", focus: [0.5, 0.8],
      place: { en: "Etihad Towers, Abu Dhabi", hu: "Etihad Towers, Abu-Dzabi" },
      text: { en: "In Fast & Furious a car jumps between these towers. We just took a photo.", hu: "A Halálos iramban itt autóval ugratnak toronyból toronyba. Mi csak fotóztunk." },
      alt: { en: "Rajmi and his sister in front of tall blue glass towers", hu: "Rajmi és a testvére magas, kék üvegtornyok előtt" },
    },
    {
      id: "emirates-palace", landmark: "abu-dhabi", date: "2026-01-29", upright: true, photo: "photos/emirates-palace.jpg", focus: [0.5, 0.82],
      place: { en: "Emirates Palace, Abu Dhabi", hu: "Emirates Palace, Abu-Dzabi" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi and his sister by a carved red balustrade, a palace behind them", hu: "Rajmi és a testvére egy faragott vörös korlátnál, mögöttük egy palota" },
    },
    {
      id: "grand-mosque", landmark: "abu-dhabi", date: "2026-01-29", upright: true, photo: "photos/grand-mosque.jpg", focus: [0.5, 0.8],
      place: { en: "Grand Mosque, Abu Dhabi", hu: "Nagymecset, Abu-Dzabi" },
      text: { en: "White marble everywhere I looked. Even my shirt matched.", hu: "Fehér márvány, amerre csak néztem. Még a pólóm is passzolt hozzá." },
      alt: { en: "Rajmi by the white domes and arches of the Sheikh Zayed Grand Mosque", hu: "Rajmi a Sejk Zájed nagymecset fehér kupolái és árkádjai előtt" },
    },
    {
      id: "burj-khalifa", landmark: "dubai", date: "2026-01-31", upright: true, photo: "photos/burj-khalifa.jpg", focus: [0.5, 0.82],
      place: { en: "Burj Khalifa, Dubai", hu: "Burj Khalifa, Dubaj" },
      text: { en: "From the tallest building in the world, even skyscrapers look tiny.", hu: "A világ legmagasabb épületéből még a felhőkarcolók is aprók." },
      alt: { en: "Rajmi at a window high above Dubai", hu: "Rajmi egy ablaknál, magasan Dubaj fölött" },
    },
    {
      id: "museum-of-the-future", landmark: "dubai", date: "2026-02-01", upright: true, photo: "photos/museum-of-the-future.jpg", focus: [0.5, 0.72],
      place: { en: "Museum of the Future, Dubai", hu: "A Jövő Múzeuma, Dubaj" },
      text: { en: "The future is silver, shiny and surprisingly good to lean on.", hu: "A jövő ezüst, fényes, és meglepően jól lehet neki támaszkodni." },
      alt: { en: "Rajmi leaning on a rail on a silver terrace, the Dubai skyline behind him", hu: "Rajmi egy ezüst terasz korlátjának dőlve, mögötte Dubaj felhőkarcolói" },
    },
    {
      id: "al-badayer", landmark: "dubai", date: "2026-02-03", upright: true, photo: "photos/al-badayer.jpg", focus: [0.5, 0.8],
      place: { en: "Al Badayer, Sharjah", hu: "Al Badayer, Sardzsa" },
      text: { en: "Sand to the horizon. The rest is in my shoes.", hu: "Homok a horizontig. A többi a cipőmben." },
      alt: { en: "Rajmi from behind in a red and white headscarf, sitting on a sand dune", hu: "Rajmi hátulról, piros-fehér kendőben, egy homokdűnén ülve" },
    },
    {
      id: "berlin", landmark: "berlin", date: "2026-05-15", upright: false, photo: "photos/berlin.jpg", focus: [0.5, 0.55],
      place: { en: "Berlin, Germany", hu: "Berlin, Németország" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi and two friends arm in arm on a blue evening, the Brandenburg Gate lit up behind them", hu: "Rajmi és két barátja összekarolva a kék estében, mögöttük a kivilágított Brandenburgi kapu" },
    },
    {
      id: "bari", landmark: "bari", date: "2026-06-17", upright: true, photo: "photos/bari.jpg", focus: [0.5, 0.8],
      place: { en: "Bari, Italy", hu: "Bari, Olaszország" },
      text: { en: "The strongest hug in southern Italy. My sister doesn't do small ones.", hu: "Dél-Olaszország legerősebb ölelése. A tesóm félgőzzel nem ölel." },
      alt: { en: "Rajmi's sister hugging him in front of an arched door in a red wall", hu: "Rajmit megöleli a testvére egy vörös fal íves kapuja előtt" },
    },
    {
      id: "hohe-wand", landmark: "lower-austria", date: "2026-06-27", upright: true, photo: "photos/hohe-wand.jpg", focus: [0.5, 0.88],
      place: { en: "Hohe Wand, Austria", hu: "Hohe Wand, Ausztria" },
      text: { en: "Helmet for the rocks, hat for the sun, break for me.", hu: "Sisak a köveknek, kalap a napnak, szünet nekem." },
      alt: { en: "Rajmi with a thumbs up on a rock ledge, a yellow climbing helmet beside him", hu: "Rajmi feltartott hüvelykujjal egy sziklapárkányon, mellette sárga mászósisak" },
    },
    {
      id: "schneeberg", landmark: "lower-austria", date: "2026-07-18", upright: true, photo: "photos/schneeberg.jpg", focus: [0.5, 0.7],
      place: { en: "Schneeberg, Austria", hu: "Schneeberg, Ausztria" },
      text: { en: "", hu: "" },
      alt: { en: "Rajmi between dark rocks under a huge cloudy sky", hu: "Rajmi sötét sziklák között, hatalmas felhős ég alatt" },
    },
    {
      id: "orava", landmark: "orava", date: "2026-09-25", upright: true, photo: "photos/orava.jpg", focus: [0.5, 0.7],
      place: { en: "Orava Castle, Slovakia", hu: "Árva vára, Szlovákia" },
      text: { en: "Nosferatu was filmed here. The four of us came by daylight, just in case.", hu: "Itt forgatták a Nosferatut. Mi négyen azért inkább nappal jöttünk." },
      alt: { en: "Rajmi and three friends on stone steps below Orava Castle", hu: "Rajmi és három barátja egy kőlépcsőn, Árva vára alatt" },
    },
    {
      id: "krakow", landmark: "krakow", date: "2026-09-27", upright: false, photo: "photos/krakow.jpg",
      place: { en: "Kraków, Poland", hu: "Krakkó, Lengyelország" },
      text: { en: "Same four, one country further, and still on speaking terms.", hu: "Ugyanaz a négy ember, egy országgal arrébb, és még mindig jóban vagyunk." },
      alt: { en: "Rajmi and three friends arm in arm in front of St. Mary's Basilica", hu: "Rajmi és három barátja összekapaszkodva a Mária-templom előtt" },
    },
    {
      id: "neuschwanstein", landmark: "neuschwanstein", date: "2026-12-12", upright: true, photo: "photos/neuschwanstein.jpg", focus: [0.5, 0.08],
      place: { en: "Neuschwanstein, Germany", hu: "Neuschwanstein, Németország" },
      text: { en: "Fairy-tale castle, real snow, completely wrong shoes.", hu: "Mesebeli kastély, igazi hó, teljesen rossz cipő." },
      alt: { en: "Rajmi and a friend in the snow, Neuschwanstein castle behind them", hu: "Rajmi és egy barátja a hóban, mögöttük a neuschwansteini kastély" },
    },
    {
      id: "murau", landmark: "murau", date: "2026-12-20", upright: true, // this winter; the day is a guess, it only decides the order
      place: { en: "Murau, Austria", hu: "Murau, Ausztria" },
      text: { en: "", hu: "" },
      alt: { en: "Four friends in ski gear, arm in arm on the snow, mountains behind them", hu: "Négy barát síruhában, egymást átkarolva a hóban, mögöttük hegyek" },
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

  /* The map behind the house: tap Hungary and it opens.
   *
   * Our own house is not on it, and it must not be: this page and these files are public. The one on the big map stands in
   * the middle of the country, for all of Hungary.
   *
   * id      a postcard with this id as its landmark belongs here
   * name    one word is enough when it is the same in both languages
   * sprite  its drawing in tools/towns.py; without one it is a little church
   * what    optional: what the drawing shows
   *
   * All the small surprises between the towns are listed in js/magyar.js.
   */
  hungary: [
    { id: "budapest", sprite: "parliament", name: "Budapest", what: { en: "The Parliament", hu: "Országház" }, at: [19.47, 47.5] },
    { id: "balaton", sprite: "tihany", name: { en: "Lake Balaton", hu: "Balaton" }, what: { en: "Tihany Abbey", hu: "Tihanyi apátság" }, at: [17.82, 46.96] },
    { id: "esztergom", sprite: "esztergom", name: "Esztergom", what: { en: "The Basilica", hu: "Bazilika" }, at: [18.62, 47.7] },
    { id: "gyor", sprite: "gyor", name: "Győr", what: { en: "City Hall", hu: "Városháza" }, at: [17.66, 47.6] },
    { id: "sopron", sprite: "sopron", name: "Sopron", what: { en: "Firewatch Tower", hu: "Tűztorony" }, at: [16.72, 47.52] },
    { id: "keszthely", sprite: "keszthely", name: "Keszthely", what: { en: "Festetics Palace", hu: "Festetics-kastély" }, at: [16.98, 46.68] },
    { id: "szekesfehervar", sprite: "bory", name: "Székesfehérvár", what: { en: "Bory Castle", hu: "Bory-vár" }, at: [18.33, 47.13] },
    { id: "pecs", sprite: "pecs", name: "Pécs", what: { en: "Mosque of Pasha Qasim", hu: "Gázi Kászim pasa dzsámija" }, at: [18.16, 46.0] },
    { id: "holloko", sprite: "holloko", name: "Hollókő", what: { en: "The old village", hu: "Ófalu" }, at: [19.52, 47.92] },
    { id: "eger", sprite: "eger", name: "Eger", what: { en: "Castle and minaret", hu: "Vár és minaret" }, at: [20.42, 47.8] },
    { id: "miskolc", sprite: "diosgyor", name: "Miskolc", what: { en: "Diósgyőr Castle", hu: "Diósgyőri vár" }, at: [20.86, 48.1] },
    { id: "tokaj", sprite: "tokaj", name: "Tokaj", what: { en: "Wine cellars", hu: "Borospincék" }, at: [21.45, 48.06] },
    { id: "debrecen", sprite: "debrecen", name: "Debrecen", what: { en: "The Great Church", hu: "Nagytemplom" }, at: [21.72, 47.46] },
    { id: "gyula", sprite: "gyula", name: "Gyula", what: { en: "The castle", hu: "Gyulai vár" }, at: [21.22, 46.56] },
    { id: "szeged", sprite: "szeged", name: "Szeged", what: { en: "The Votive Church", hu: "Fogadalmi templom" }, at: [20.16, 46.2] },
    { id: "kecskemet", sprite: "kecskemet", name: "Kecskemét", what: { en: "Cifra Palace", hu: "Cifrapalota" }, at: [19.86, 46.75] },
  ],

  /* The map behind Budapest: tap the capital on the map of Hungary and it opens.
   *
   * The same as above, with two differences:
   * at      counts art pixels from the left and from the top of img/budapest/land-summer.png: this is no street map
   * say     what it says when somebody taps it
   *
   * The drawings are in tools/sights.py. All the small surprises in between are listed in js/pesti.js.
   */
  budapest: [
    { id: "orszaghaz", sprite: "bigparliament", name: { en: "The Parliament", hu: "Országház" }, what: { en: "Kossuth Square", hu: "Kossuth tér" }, at: [440, 353], say: { en: "I'm 96 metres tall. So is the Basilica. We don't talk about it.", hu: "96 méter magas vagyok. A Bazilika is. Erről nem beszélünk." } },
    { id: "bazilika", sprite: "basilica", name: { en: "St Stephen's Basilica", hu: "Szent István-bazilika" }, what: { en: "St Stephen's Square", hu: "Szent István tér" }, at: [458, 404], say: { en: "I'm 96 metres tall. So is the Parliament. We should talk about it.", hu: "96 méter magas vagyok. A Parlament is. Erről azért beszélhetnénk." } },
    { id: "budai-var", sprite: "budacastle", name: { en: "Buda Castle", hu: "Budai vár" }, what: { en: "Castle Hill", hu: "Várhegy" }, at: [330, 403], say: { en: "I've been rebuilt more often than you've restarted your computer.", hu: "Engem többször újraépítettek, mint ahányszor te újraindítottad a géped." } },
    { id: "halaszbastya", sprite: "bastion", name: { en: "Fisherman's Bastion", hu: "Halászbástya" }, what: { en: "And Matthias Church", hu: "Meg a Mátyás-templom" }, at: [332, 344], say: { en: "The only battle up here is for the best selfie spot.", hu: "Itt fent csak a legjobb szelfihelyért folyik harc." } },
    { id: "gellert-hegy", sprite: "citadella", name: { en: "Gellért Hill", hu: "Gellért-hegy" }, what: { en: "The Citadella", hu: "Citadella" }, at: [356, 450], say: { en: "“Just one more bend.” They've been saying that for six bends.", hu: "„Már csak egy kanyar.” Ezt mondták hat kanyarral ezelőtt is." } },
    { id: "gellert-furdo", sprite: "gellert", name: { en: "Gellért Baths", hu: "Gellért fürdő" }, what: { en: "At the foot of the hill", hu: "A hegy lábánál" }, at: [380, 483], say: { en: "No sea? No problem. We have a button for waves.", hu: "Nincs tenger? Sebaj. A hullámokhoz van egy gombunk." } },
    { id: "margitsziget", sprite: "watertower", name: { en: "Margaret Island", hu: "Margitsziget" }, what: { en: "The Water Tower", hu: "Víztorony" }, at: [401, 276], say: { en: "Full of water, on an island, and I still can't swim.", hu: "Tele vagyok vízzel, szigeten lakom, és még mindig nem tudok úszni." } },
    { id: "janos-hegy", sprite: "lookout", name: { en: "János Hill", hu: "János-hegy" }, what: { en: "Elizabeth Lookout", hu: "Erzsébet-kilátó" }, at: [252, 262], say: { en: "527 metres. From up here even the traffic jam looks tidy.", hu: "527 méter. Innen még a dugó is rendezettnek tűnik." } },
    { id: "operahaz", sprite: "opera", name: { en: "The Opera House", hu: "Operaház" }, what: { en: "Andrássy Avenue", hu: "Andrássy út" }, at: [508, 386], say: { en: "I wasn't allowed to be bigger than Vienna's. Prettier? Nobody mentioned that.", hu: "Nem lehettem nagyobb a bécsinél. Szebb? Arról nem volt szó." } },
    { id: "hosok-tere", sprite: "heroes", name: { en: "Heroes' Square", hu: "Hősök tere" }, what: { en: "The end of Andrássy Avenue", hu: "Az Andrássy út végén" }, at: [560, 326], say: { en: "Seven chieftains, one archangel, four hundred skateboards.", hu: "Hét vezér, egy arkangyal, négyszáz gördeszka." } },
    { id: "szechenyi", sprite: "baths", name: { en: "Széchenyi Baths", hu: "Széchenyi fürdő" }, what: { en: "City Park", hu: "Városliget" }, at: [596, 291], say: { en: "Snow on your hat, 38 degrees everywhere else.", hu: "A sapkádon hó, alatta 38 fok." } },
    { id: "vajdahunyad", sprite: "vajdahunyad", name: { en: "Vajdahunyad Castle", hu: "Vajdahunyad vára" }, what: { en: "City Park", hu: "Városliget" }, at: [618, 350], say: { en: "The first version of me was cardboard. Then things got serious.", hu: "Először kartonból voltam. Aztán komolyra fordult a dolog." } },
    { id: "zsinagoga", sprite: "synagogue", name: { en: "The Great Synagogue", hu: "Dohány utcai zsinagóga" }, what: { en: "Dohány Street", hu: "Erzsébetváros" }, at: [510, 436], say: { en: "The largest one in Europe. And yes, that's an organ you hear.", hu: "Európában én vagyok a legnagyobb. És igen, ez tényleg orgona." } },
    { id: "vasarcsarnok", sprite: "market", name: { en: "The Great Market Hall", hu: "Nagy Vásárcsarnok" }, what: { en: "Fővám Square", hu: "Fővám tér" }, at: [470, 466], say: { en: "Paprika downstairs, lángos upstairs, self-control nowhere.", hu: "Lent paprika, fent lángos, önuralom sehol." } },
    { id: "keleti", sprite: "keleti", name: { en: "Keleti Station", hu: "Keleti pályaudvar" }, what: { en: "Baross Square", hu: "Baross tér" }, at: [594, 406], say: { en: "They call me the Eastern Station. The train to Vienna leaves from here.", hu: "Keleti vagyok. Innen megy a bécsi vonat. Ne kérdezd." } },
    { id: "new-york", sprite: "cafe", name: { en: "New York Palace", hu: "New York-palota" }, what: { en: "The Grand Boulevard", hu: "Nagykörút" }, at: [550, 428], say: { en: "They say the key is at the bottom of the Danube, so that I can never close.", hu: "Azt mondják, a kulcsom a Duna alján van, hogy sose zárhassak be." } },
  ],

  /* The backpack in the corner of the map of Hungary.
   *
   * id          which drawing the note belongs to: "closed" is there before the bag opens, "me" is the name label
   * name, text  what the note says. A name can be one word for both languages
   * link        optional: a button under the note
   * season      optional: the seasons in which it is there
   *
   * Take a line out and that thing stays at home. The drawings are in tools/backpack.py.
   */
  backpack: [
    { id: "closed", name: { en: "Hello!", hu: "Szia!" }, text: { en: "Somebody's backpack is at the door. Go on, open it.", hu: "Valaki hátizsákja áll az ajtónál. Nyugodtan nyisd ki." } },
    { id: "me", name: { en: "Hi, I'm Rajmi!", hu: "Szia, Rajmi vagyok!" }, text: { en: "Everything I like fits in one backpack. Tap something.", hu: "Minden, amit szeretek, belefér egy hátizsákba. Koppints valamire!" } },
    { id: "laptop", name: "MacBook", text: { en: "I'm a computer science engineer. Yes, I've tried turning it off and on.", hu: "Mérnökinformatikus vagyok. Igen, próbáltam már ki- és bekapcsolni." } },
    { id: "tablet", name: "iPad", text: { en: "For anime and Netflix. One more episode of Death Note, I promise.", hu: "Animére és Netflixre. Csak még egy Death Note-rész, becsszó." } },
    { id: "reader", name: "Kindle", text: { en: "The Witcher books live in here. Geralt travels light.", hu: "Itt laknak a Vaják-könyvek. Geralt könnyű csomaggal utazik." } },
    { id: "pad", name: { en: "Controller", hu: "Kontroller" }, text: { en: "For rainy days, and for “just one more level”.", hu: "Esős napokra, meg a „na, még egy pálya” estékre." } },
    { id: "phone", name: "Instagram", text: { en: "Want to see me with more pixels?", hu: "Több pixellel is megnéznél?" }, link: { text: "@rajmunddongo", url: "https://www.instagram.com/rajmunddongo/" } },
    { id: "buds", name: "AirPods Pro", text: { en: "If I don't answer, these are in.", hu: "Ha nem válaszolok, ez van a fülemben." } },
    { id: "boots", name: { en: "Hiking boots", hu: "Túrabakancs" }, text: { en: "If there's a mountain nearby, these are coming with me.", hu: "Ha van a közelben hegy, ez biztosan jön velem." } },
    { id: "shoes", name: { en: "Running shoes", hu: "Futócipő" }, text: { en: "I like to run. Sometimes even without a train to catch.", hu: "Szeretek futni. Néha még akkor is, ha épp nem megy el a vonat." } },
    { id: "ferrata", season: ["spring", "summer", "autumn"], name: { en: "Via ferrata set", hu: "Via ferrata szett" }, text: { en: "Two carabiners, one steel cable, and I'm happy.", hu: "Két karabiner, egy drótkötél, és már boldog is vagyok." } },
    { id: "skis", season: ["winter"], name: { en: "Skis", hu: "Síléc" }, text: { en: "Same mountains, only now we go down.", hu: "Ugyanazok a hegyek, csak most lefelé." } },
    { id: "cody", name: "Cody", text: { en: "Our head of security. He wasn't sleeping, he was listening.", hu: "A biztonsági főnökünk. Nem aludt, csak hallgatózott." } },
  ],
};
