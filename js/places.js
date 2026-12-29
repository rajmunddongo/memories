/* Your memories. This is the only file you need to edit.
 *
 * at          longitude, latitude
 * picture     the front of the postcard: img/postcards/<id>.png, 128 x 96 pixels (upright: 96 x 128)
 * text        what is written on the back
 * date        puts the postcards in order and dates the passport stamp; the postcard itself does not show it
 * photo       optional: the original photo, shown by the "See the photo" button
 * focus       optional: which part a small preview shows, 0 to 1 from the left and from the top
 *
 * A country listed under "countries" lights up on the map, gets a flag and a passport stamp.
 * As soon as it has a postcard, its landmark takes the place of the flag.
 */
window.MEMORIES = {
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
    { id: "uae", map: "United Arab Emirates", name: { en: "United Arab Emirates", hu: "Egyesült Arab Emírségek" }, place: { en: "Dubai", hu: "Dubaj" }, at: [52.6, 23.9] },
  ],

  /* Landmarks on the map. Several postcards can share one. */
  landmarks: [
    { id: "crete", country: "greece", sprite: "crete", name: { en: "Crete", hu: "Kréta" }, at: [24.9, 35.2] },
    { id: "amsterdam", country: "netherlands", sprite: "amsterdam", name: { en: "Amsterdam", hu: "Amszterdam" }, at: [4.9, 52.3] },
    { id: "paris", country: "france", sprite: "paris", name: { en: "Paris", hu: "Párizs" }, at: [2.35, 48.7] },
    { id: "prague", country: "czechia", sprite: "prague", name: { en: "Prague", hu: "Prága" }, at: [14.42, 50.05] },
    { id: "stockholm", country: "sweden", sprite: "vasa", name: { en: "Stockholm", hu: "Stockholm" }, at: [18.9, 59.2] },
    { id: "tenerife", country: "spain", sprite: "tenerife", name: { en: "Tenerife", hu: "Tenerife" }, at: [-16.55, 28.2] },
    { id: "london", country: "uk", sprite: "london", name: { en: "London", hu: "London" }, at: [-0.5, 51.4] },
    { id: "neuschwanstein", country: "germany", sprite: "castle", name: { en: "Neuschwanstein", hu: "Neuschwanstein" }, at: [10.75, 47.4] },
  ],

  postcards: [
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
