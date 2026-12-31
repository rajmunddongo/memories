/* Everything there is to find on the map of Budapest: who, where, when, and what they say.
 *
 * The same fields as in js/magyar.js, with these differences:
 *   at       art pixels from the left and from the top of the map, like the sights in js/places.js
 *   same     it does not turn round on the way back; rise: its way goes uphill
 *   with     whoever reacts together with it
 *   front    it is drawn as if it stood that much closer
 *   hide     nothing of it is drawn to the left of this line
 *   below    what it says stands under it, because something happens above
 *
 * LINES go along a way (tools/budapest.py knows them): cars, how far apart, how fast; back: there and back again, else round and round.
 */
(function () {
  "use strict";

  const WARM = ["spring", "summer", "autumn"], rest = (a, b, n) => [...Array(n).fill(a), b]; // mostly one drawing, now and then the other
  const hourglass = (s, burst, say, bye) => ({ id: "hourglass", at: [538, 284], f: ["hourglass-" + s + "0", "hourglass-" + s + "1"], ms: 260, s: [s], turns: true, burst, name: { en: "The big hourglass", hu: "A nagy homokóra" }, say, bye });

  const SCENERY = [
    /* ------------------------------------------------------------------ whoever turns the year stands at the edge of City Park */
    hourglass("winter", "snow", { en: "Winter! Even the sand is frozen.", hu: "Tél! Még a homok is megfagyott." }, { en: "Flip! Here comes spring.", hu: "Fordulok! Jön a tavasz." }),
    hourglass("spring", "petals", { en: "Spring! It lasts about half an hour here. Hurry.", hu: "Tavasz! Nálunk nagyjából fél óráig tart. Siess." }, { en: "Flip! Straight to 38 degrees.", hu: "Fordulok! Mindjárt 38 fok lesz." }),
    hourglass("summer", "sparks", { en: "Summer! Everybody has gone to the lake.", hu: "Nyár! Mindenki lement a Balatonra." }, { en: "Flip! Time for jumpers.", hu: "Fordulok! Elő a pulcsikkal!" }),
    hourglass("autumn", "leaves", { en: "Autumn! The rain comes from the side.", hu: "Ősz! Oldalról esik az eső." }, { en: "Flip! Let it snow.", hu: "Fordulok! Jöhet a hó." }),

    /* ------------------------------------------------------------------ the Danube and its bridges */
    { id: "tunnel", at: [351, 368], f: ["tunnel"], front: 14, with: "bridge", below: true, burst: "rain", name: { en: "The Tunnel", hu: "Az Alagút" }, say: { en: "Is it raining? Then the bridge has to come in.", hu: "Esik? Akkor be kell tolni a hidat." } },
    { id: "bridge", at: [385, 374], f: ["chainbridge"], go: "tuck", hide: 351, below: true, burst: "rain", name: { en: "The Chain Bridge", hu: "Lánchíd" }, say: { en: "Rain! Into the tunnel, before I rust!", hu: "Esik! Gyorsan az Alagútba, mielőtt megrozsdásodom!" } },
    { id: "margit", at: [394, 315], f: ["margaretbridge"], burst: "sparks", name: { en: "Margaret Bridge", hu: "Margit híd" }, say: { en: "I'm not crooked. I'm looking at the island.", hu: "Nem görbe vagyok, csak a szigetet nézem." } },
    { id: "erzsebet", at: [395, 413], f: ["elizabethbridge"], burst: "sparks", name: { en: "Elizabeth Bridge", hu: "Erzsébet híd" }, say: { en: "No lions, no golden birds. Just good lines.", hu: "Se oroszlán, se aranymadár. Cserébe jó vonalaim vannak." } },
    { id: "szabadsag", at: [409, 439], f: ["libertybridge"], up: "libertypicnic", burst: "sparks", name: { en: "Liberty Bridge", hu: "Szabadság híd" }, say: { en: "Room for one more up here? We've got pretzel sticks.", hu: "Elfér még valaki? Hoztunk ropit." } },
    { id: "petofi", at: [428, 466], f: ["petofibridge"], burst: "hearts", name: { en: "Petőfi Bridge", hu: "Petőfi híd" }, say: { en: "Nobody ever takes my picture. Thank you!", hu: "Engem sose fotóz senki. Köszönöm!" } },
    { id: "megyeri", at: [441, 193], f: ["megyeribridge"], burst: "sparks", name: { en: "Megyeri Bridge", hu: "Megyeri híd" }, say: { en: "They let the internet vote on my name. Never again.", hu: "A nevemről az interneten szavaztak. Soha többé." } },
    { id: "kayak", at: [432, 481], f: ["kayak0", "kayak1"], ms: 420, s: WARM, go: "stroll", far: 4, pace: 0.006, burst: "rain", name: { en: "Kayaker", hu: "Kajakos" }, say: { en: "Left. Right. Left. Duck!", hu: "Bal. Jobb. Bal. Kacsa!" } },
    { id: "polo", at: [387, 340], f: rest("polo0", "polo1", 3), ms: 700, up: "polo1", burst: "rain", name: { en: "Water polo player", hu: "Vízilabdázó" }, say: { en: "Nine Olympic golds. The water is still cold.", hu: "Kilenc olimpiai arany. A víz ettől még hideg." } },
    { id: "rakpart", at: [415, 391], f: ["quay"], bob: 1, s: ["spring"], burst: "rain", name: { en: "High water on the lower quay", hu: "Árvíz az alsó rakparton" }, say: { en: "Quay closed. Today the Danube is driving.", hu: "Rakpart lezárva. Ma a Duna közlekedik rajta." } },
    { id: "festival", at: [423, 236], f: ["stage0", "stage1"], ms: 380, s: ["summer"], glow: true, burst: "sparks", name: { en: "Rock star on the festival island", hu: "Rocksztár a Szigeten" }, say: { en: "Hello, Bucharest!", hu: "Helló, Bukarest!" } },
    { id: "tent", at: [423, 226], f: ["tent0"], up: "tent1", s: ["autumn", "winter", "spring"], burst: "leaves", name: { en: "The last tent on the festival island", hu: "Az utolsó sátor a Szigeten" }, say: { en: "Is the festival over already?", hu: "Miért, vége van már a fesztiválnak?" } },
    { id: "fountain", at: [402, 304], f: ["fountain0", "fountain1", "fountain2", "fountain1"], ms: 340, whirl: true, glow: true, burst: "rain", name: { en: "The Musical Fountain", hu: "Zenélő szökőkút" }, say: { en: "Any requests? I know everything with splashing in it.", hu: "Van kívánságszám? Bármit eljátszom, amiben csobbanás van." } },
    { id: "runner", at: [402, 286], f: ["runner0", "runner1"], ms: 150, go: "stroll", far: 8, pace: 0.02, burst: "sparks", name: { en: "Runner on Margaret Island", hu: "Futó a Margitszigeten" }, say: { en: "One lap is over five kilometres. I'm taking the short cut.", hu: "Egy kör több mint öt kilométer. Én inkább levágom." } },
    { id: "romai", at: [376, 238], f: ["romai"], s: ["summer"], burst: "rain", name: { en: "Summer on the Roman Beach", hu: "Nyár a Római-parton" }, say: { en: "Feet in the Danube, spritzer in hand. Do not disturb.", hu: "Láb a Dunában, fröccs a kézben. Ne zavarj." } },

    /* ------------------------------------------------------------------ Castle Hill and around it */
    { id: "orseg", at: [296, 340], f: rest("guard0", "guard1", 5), ms: 700, up: "guard1", burst: "rain", name: { en: "Guard of the Fisherman's Bastion", hu: "A Halászbástya őre" }, say: { en: "A hundred years up here, and all I've caught is this boot.", hu: "Száz éve horgászom idefent. Eddig egy csizmát fogtam." } },
    { id: "raven", at: [367, 340], f: ["raven0"], up: "raven1", burst: "sparks", name: { en: "King Matthias's raven", hu: "Mátyás király hollója" }, say: { en: "What ring? I haven't got any… oops.", hu: "Miféle gyűrű? Nincs nálam semmi… hoppá." } },
    { id: "turul", at: [284, 402], f: ["turul0"], up: "turul1", burst: "sparks", name: { en: "The Turul", hu: "Turul" }, say: { en: "Not an eagle. Definitely not a pigeon.", hu: "Nem sas vagyok. És főleg nem galamb." } },
    { id: "siklo", at: [368, 396], f: ["siklo0", "siklo0", "siklo1", "siklo2", "siklo3", "siklo3", "siklo2", "siklo1"], ms: 800, burst: "sparks", name: { en: "The Castle Hill Funicular", hu: "Budavári Sikló" }, say: { en: "The ride: ninety-five metres. The queue: longer.", hu: "A pálya kilencvenöt méter. A sor hosszabb." } },
    { at: [311, 364], f: ["labyrinth"], dark: false, burst: "sand", name: { en: "The labyrinth under the castle", hu: "Labirintus a vár alatt" }, say: { en: "Zzz… Come back when it's dark.", hu: "Zzz… Gyere vissza, ha már sötét van." } },
    { id: "count", at: [311, 364], f: rest("count0", "count1", 4), ms: 900, dark: true, up: "count1", glow: true, burst: "hearts", name: { en: "The count from the labyrinth", hu: "A gróf a labirintusból" }, say: { en: "Good morning! Is there any tomato juice?", hu: "Jó reggelt! Paradicsomlé van?" } },
    { id: "cherry", at: [288, 362], f: ["cherry"], s: ["spring"], burst: "petals", name: { en: "Blossom on Castle Hill", hu: "Virágzó fák a Várban" }, say: { en: "Everybody takes the same photo here. Go on, you too.", hu: "Itt mindenki ugyanazt a képet lövi. Gyerünk, te is." } },
    { id: "barrel", at: [314, 452], f: ["barrel0"], up: "barrel1", burst: "sand", name: { en: "Saint Gellért's barrel", hu: "Szent Gellért hordója" }, say: { en: "Next time I'm taking the stairs.", hu: "Legközelebb inkább lépcsőn megyek." } },
    { id: "witches", at: [310, 420], f: ["witch0", "witch1"], ms: 220, dark: true, go: "hover", burst: "sparks", name: { en: "Witches over Gellért Hill", hu: "Boszorkányok a Gellért-hegy felett" }, say: { en: "The only free parking in Buda.", hu: "Az egyetlen ingyenes parkoló Budán." } },

    /* ------------------------------------------------------------------ the hills of Buda */
    { id: "libego", at: [286, 296], f: ["chairlift0", "chairlift1", "chairlift2"], ms: 420, up: "chairlift3", burst: "leaves", name: { en: "The Zugliget chairlift", hu: "Zugligeti Libegő" }, say: { en: "Who has just lost a shoe? Again?", hu: "Ki hagyta el a cipőjét? Már megint?" } },
    { id: "cog", at: [272, 380], f: ["cog"], go: "stroll", far: 13, pace: 0.008, same: true, rise: 0.25, burst: "sparks", name: { en: "The Cogwheel Railway", hu: "Fogaskerekű" }, say: { en: "On paper I'm tram number 60. Don't tell the real trams.", hu: "Papíron én vagyok a 60-as villamos. El ne mondd a többinek." } },
    { id: "strudel", at: [252, 316], f: ["strudel"], s: ["spring", "summer"], burst: "hearts", name: { en: "The strudel hut at Normafa", hu: "Normafai rétes" }, say: { en: "Cherry, poppy seed or cottage cheese? Yes.", hu: "Meggyes, mákos vagy túrós? Igen." } },
    { id: "leaves", at: [252, 316], f: ["leafpile0"], up: "leafpile1", s: ["autumn"], burst: "leaves", name: { en: "A heap of leaves at Normafa", hu: "Avarkupac Normafán" }, say: { en: "Nobody here. Only leaves.", hu: "Nincs itt senki. Csak levelek." } },
    { id: "ski", at: [252, 316], f: ["skier0", "skier1"], ms: 340, s: ["winter"], go: "stroll", far: 11, pace: 0.012, burst: "snow", name: { en: "Skier at Normafa", hu: "Síelő Normafán" }, say: { en: "Two centimetres of snow! Skis on!", hu: "Két centi hó! Lécet fel!" } },
    { id: "boar", at: [330, 292], f: ["boar0", "boar1"], ms: 260, go: "stroll", far: 10, pace: 0.009, burst: "leaves", name: { en: "Wild boars in the 2nd district", hu: "Vaddisznók a II. kerületben" }, say: { en: "We've just moved here. Good schools, delicious gardens.", hu: "Most költöztünk ide. Jó iskolák, finom kertek." } },
    { id: "gulbaba", at: [348, 268], f: ["gulbaba"], burst: "petals", name: { en: "Gül Baba, father of roses", hu: "Gül Baba, a rózsák atyja" }, say: { en: "A rose? A coffee? One hill, two hobbies.", hu: "Egy rózsát? Egy kávét? Egy domb, két hobbi." } },
    { id: "legionary", at: [352, 226], f: ["legionary"], burst: "rain", name: { en: "A Roman in Aquincum", hu: "Egy római Aquincumban" }, say: { en: "I came, I saw, I took a bath.", hu: "Jöttem, láttam, fürödtem." } },
    { id: "panel", at: [292, 484], f: ["panel"], burst: "sparks", name: { en: "A block of flats", hu: "Panelház" }, say: { en: "Tenth floor. The lift is having a rest.", hu: "Tizedik emelet. A lift épp pihen." } },
    { id: "vizsla", at: [328, 488], f: ["vizsla0", "vizsla1"], ms: 240, go: "stroll", far: 7, pace: 0.018, burst: "hearts", name: { en: "Vizsla with a ball", hu: "Vizsla labdával" }, say: { en: "Throw it! No, don't take it! Throw it!", hu: "Dobd el! Nem, ne vedd el! Dobd el!" } },

    /* ------------------------------------------------------------------ Pest, inside the Grand Boulevard */
    { id: "crown", at: [488, 350], f: ["crown"], burst: "sparks", name: { en: "The Holy Crown", hu: "A Szent Korona" }, say: { en: "The cross was always like this. I swear.", hu: "A kereszt mindig ilyen volt. Esküszöm." } },
    { id: "pigeon", at: [429, 402], f: rest("pigeon0", "pigeon1", 3), ms: 420, up: "pigeon1", burst: "sand", name: { en: "City pigeon", hu: "Pesti galamb" }, say: { en: "Is that your scone? It was.", hu: "Az a te pogácsád? Csak volt." } },
    { id: "wheel", at: [442, 433], f: ["wheel0", "wheel1", "wheel2", "wheel3"], ms: 420, whirl: true, glow: true, burst: "sparks", name: { en: "The Ferris wheel", hu: "Óriáskerék" }, say: { en: "Faster? You did finish your lángos first?", hu: "Gyorsabban? A lángost azért megetted már?" } },
    { id: "beer", at: [437, 450], f: rest("mugs0", "mugs1", 1), ms: 1100, burst: "rain", name: { en: "Two beers", hu: "Két korsó sör" }, say: { en: "We don't clink. Not since 1849.", hu: "Sörrel nem koccintunk. 1849 óta." } },
    { id: "ticket", at: [583, 432], f: ["inspector0"], up: "inspector1", burst: "sparks", name: { en: "Ticket inspector", hu: "Ellenőr" }, say: { en: "Tickets, please! Didn't see me, did you?", hu: "Jegyeket, bérleteket! Ugye, hogy nem láttál?" } },
    { id: "lush", at: [478, 431], f: ["lush0", "lush0", "lush0", "lush1", "lush1"], ms: 420, burst: "petals", name: { en: "Lush, Fashion Street", hu: "Lush, Fashion Street" }, say: { en: "Lush has the best perfumes!", hu: "A Lushnak vannak a legjobb parfümjei!" } },
    { id: "metro", at: [536, 356], f: ["metro0", "metro0", "metro0", "metro0", "metro1", "metro2", "metro3", "metro3", "metro3", "metro4", "metro5", "metro6"], ms: 300, burst: "sparks", name: { en: "The little underground", hu: "Kisföldalatti" }, say: { en: "Running since 1896. Tall people, mind your heads.", hu: "1896 óta járok. Aki magas, vigyázzon a fejére!" } },
    { id: "snail", at: [513, 337], f: ["snail0", "snail1"], ms: 700, go: "stroll", far: 5, pace: 0.0016, burst: "hearts", name: { en: "Kakaós csiga, a cocoa snail", hu: "Kakaós csiga" }, say: { en: "I'm fresh. I never said I was fast.", hu: "Friss vagyok. Azt nem mondtam, hogy gyors." } },
    { id: "dobos", at: [422, 381], f: ["dobos"], s: ["autumn"], burst: "hearts", name: { en: "Dobos cake", hu: "Dobostorta" }, say: { en: "Six layers, and a lid of caramel. Say hello to your dentist.", hu: "Hat lap, a tetején karamell. Üdvözlöm a fogorvosodat." } },
    { id: "rosecone", at: [485, 406], f: ["rosecone"], s: ["summer"], burst: "petals", name: { en: "Rose-shaped ice cream", hu: "Rózsafagyi" }, say: { en: "Take the photo quickly. I'm melting.", hu: "Gyorsan fotózz. Olvadok." } },
    { id: "fair", at: [422, 383], f: ["fair0", "fair1"], ms: 520, s: ["winter"], glow: true, burst: "sparks", name: { en: "The Christmas fair", hu: "Karácsonyi vásár" }, say: { en: "The lángos costs more than your flight. But look at the lights!", hu: "A lángos drágább, mint a repjegyed. De nézd a fényeket!" } },
    { id: "oldlady", at: [494, 326], f: ["oldlady0"], up: "oldlady1", burst: "sparks", name: { en: "The lady on the first floor", hu: "A néni az elsőről" }, say: { en: "I saw who came home at three this morning.", hu: "Láttam ám, ki jött haza hajnali háromkor." } },
    { id: "sweep", at: [462, 300], f: ["sweep0", "sweep1"], ms: 800, s: ["winter"], burst: "sparks", name: { en: "Chimney sweep", hu: "Kéményseprő" }, say: { en: "Quick, grab a button! I bring luck.", hu: "Gyorsan fogj meg egy gombot! Szerencsét hozok." } },

    /* ------------------------------------------------------------------ Pest, outside of it */
    { id: "trolley", at: [573, 375], f: ["trolley0"], go: "stroll", far: 6, pace: 0.012, up: "trolley1", burst: "sparks", name: { en: "Trolleybus", hu: "Trolibusz" }, say: { en: "Hang on, the poles have come off again.", hu: "Egy pillanat, megint leugrott az áramszedő." } },
    { id: "bus", at: [476, 270], f: ["bendybus0", "bendybus1"], ms: 520, go: "stroll", far: 10, pace: 0.013, burst: "sparks", name: { en: "Bendy bus", hu: "Csuklós busz" }, say: { en: "Mind the middle. It plays the accordion.", hu: "Vigyázz a közepén, harmonikázik!" } },
    { id: "ruinbar", at: [546, 460], f: ["ruinbar"], glow: true, burst: "hearts", name: { en: "Ruin bar", hu: "Romkocsma" }, say: { en: "That's not a bathtub, that's the sofa.", hu: "Az nem kád, az a kanapé." } },
    { id: "escape", at: [512, 468], f: ["escape0"], up: "escape1", burst: "sparks", name: { en: "Escape artist", hu: "Szabadulóművész" }, say: { en: "I was born here. Then I escaped.", hu: "Itt születtem. Aztán kiszabadultam." } },
    { id: "gyros", at: [541, 386], f: ["gyros0", "gyros1"], ms: 260, dark: true, glow: true, burst: "sparks", name: { en: "Gyros at three in the morning", hu: "Gyros hajnali háromkor" }, say: { en: "With everything? Of course with everything.", hu: "Mindennel? Persze hogy mindennel." } },
    { id: "stag", at: [588, 449], f: ["stagnight0", "stagnight1"], ms: 420, dark: true, burst: "hearts", name: { en: "Stag night", hu: "Legénybúcsú" }, say: { en: "His last night of freedom. The third one this month.", hu: "Az utolsó szabad estéje. Ebben a hónapban a harmadik." } },
    { id: "liszt", at: [606, 366], f: ["pianist0", "pianist0", "pianist1"], ms: 360, up: "pianist1", burst: "hearts", name: { en: "Liszt Ferenc at the piano", hu: "Liszt Ferenc a zongoránál" }, say: { en: "Don't clap yet. Nine more minutes.", hu: "Még ne tapsolj. Kilenc perc van hátra." } },
    { id: "marbles", at: [560, 480], f: rest("marbles0", "marbles1", 4), ms: 700, up: "marbles1", burst: "sand", name: { en: "Marbles on the empty lot", hu: "Golyózók a grundon" }, say: { en: "The big one is mine. The small ones are mine too.", hu: "A nagy az enyém. A kicsik is az enyémek." } },
    { id: "semmelweis", at: [506, 490], f: ["semmelweis0"], up: "semmelweis1", burst: "rain", name: { en: "Doctor Semmelweis", hu: "Semmelweis doktor" }, say: { en: "Washed your hands? With soap?", hu: "Kezet mostál? Szappannal is?" } },
    { id: "flea", at: [596, 466], f: rest("flea0", "flea1", 3), ms: 640, burst: "sparks", name: { en: "The Ecseri flea market", hu: "Ecseri piac" }, say: { en: "A real antique! Since Tuesday.", hu: "Eredeti antik! Kedd óta." } },
    { id: "airport", at: [622, 440], f: ["airport0"], up: "airport1", burst: "sparks", name: { en: "At the airport", hu: "A reptéren" }, say: { en: "Your bag is two centimetres too big.", hu: "Két centivel nagyobb a táskája." } },
    { id: "taxi", at: [630, 404], f: ["taxi0"], up: "taxi1", burst: "sparks", name: { en: "Taxi", hu: "Taxi" }, say: { en: "Taxi, my friend? Special price, only today!", hu: "Taxi, barátom? Csak ma, csak neked!" } },
    { id: "mole", at: [506, 240], f: rest("mole0", "mole1", 5), ms: 900, up: "mole1", burst: "sand", name: { en: "Metro line 5, under construction", hu: "Az 5-ös metró építése" }, say: { en: "Nearly finished. Ask my grandchildren.", hu: "Mindjárt kész. Kérdezd meg az unokáimat." } },
    { id: "hev", at: [444, 508], f: ["hev"], go: "stroll", far: 4, pace: 0.006, burst: "sparks", name: { en: "HÉV, the suburban train", hu: "HÉV" }, say: { en: "I go to the end of the world. And two stops further.", hu: "A világ végéig járok. Meg még két megállót." } },

    /* ------------------------------------------------------------------ City Park */
    { id: "anonymus", at: [587, 352], f: ["anonymus0"], up: "anonymus1", burst: "sparks", name: { en: "Anonymus, the nameless chronicler", hu: "Anonymus, a névtelen krónikás" }, say: { en: "Touch my pen and you'll pass the exam. Studying helps too.", hu: "Fogd meg a tollam, és átmész a vizsgán. Tanulni se árt." } },
    { id: "elephant", at: [640, 308], f: ["elephant0"], up: "elephant1", burst: "rain", name: { en: "Elephant in the zoo", hu: "Elefánt az állatkertben" }, say: { en: "I live in a palace. Next door there's a spa.", hu: "Palotában lakom. A szomszédban gyógyfürdő van." } },
    { id: "balloon", at: [648, 356], f: ["balloon1"], go: "hover", burst: "sparks", name: { en: "The balloon over City Park", hu: "Ballon a Városliget felett" }, say: { en: "A hundred and fifty metres up. My knees stayed down there.", hu: "Százötven méter magasan vagyok. A térdem lent maradt." } },
    { id: "rowing", at: [566, 342], f: ["rowing0", "rowing1"], ms: 520, s: WARM, go: "stroll", far: 4, pace: 0.004, burst: "rain", name: { en: "Rowing on the park lake", hu: "Csónakázók a ligeti tavon" }, say: { en: "We're not lost. It's a very small lake.", hu: "Nem tévedtünk el. Ez egy nagyon kicsi tó." } },
    { id: "rink", at: [566, 344], f: ["skater"], s: ["winter"], go: "skate", burst: "snow", name: { en: "The City Park Ice Rink", hu: "Városligeti Műjégpálya" }, say: { en: "Skating here since 1870. Falling, too.", hu: "1870 óta korcsolyázunk itt. És esünk el." } },
    { id: "majalis", at: [630, 378], f: ["virsli0", "virsli1"], ms: 520, s: ["spring"], burst: "hearts", name: { en: "The first of May in the park", hu: "Majális a Ligetben" }, say: { en: "A sausage, mustard, a balloon. That's the whole programme.", hu: "Virsli, mustár, lufi. Ennyi a program." } },

    /* ------------------------------------------------------------------ only on some days */
    { at: [522, 262], f: ["party0", "party1"], ms: 300, s: ["winter"], when: "fireworks", glow: true, burst: "sparks", name: { en: "New Year's Eve", hu: "Szilveszter" }, say: { en: "Toot-toot! Happy New Year!", hu: "Tü-tűű! Boldog új évet!" } },
    { at: [420, 454], f: ["kokarda"], s: ["spring"], when: "march", burst: "sparks", name: { en: "Cockade, 15 March", hu: "Kokárda, március 15." }, say: { en: "Happy 15th of March!", hu: "Éljen a haza!" } },
  ];

  const YEAR = window.SEASONS.guests;
  const PLANE = { id: "plane", f: ["plane-b0", "plane-b1"], ms: 420, v: 30, burst: "sparks", name: { en: "The flight to Budapest. Nearly.", hu: "A budapesti járat. Majdnem." }, say: { en: "Welcome to Bucharest! … Sorry. Wrong button.", hu: "Üdvözöljük Bukarestben! … Elnézést. Rossz gomb." }, drop: { f: "suitcase", burst: "sparks", name: { en: "Lost luggage", hu: "Elveszett bőrönd" }, say: { en: "Label says: Bucharest. Of course.", hu: "A címkén ez áll: Bukarest. Naná." } } };
  const GUESTS = { winter: [...YEAR.winter, PLANE], spring: [PLANE], summer: [...YEAR.summer, PLANE], autumn: [PLANE] };

  const CAR = ["tram4middle", "tram4mast"];
  const LINES = [
    { id: "kidsrail", way: "rail", cars: ["kidsengine", "kidscarriage", "kidslast"], gap: 11, pace: 0.009, smoke: true, name: { en: "The Children's Railway", hu: "Gyermekvasút" }, say: { en: "The conductor is eleven. Behave yourselves.", hu: "A kalauz tizenegy éves. Viselkedjetek." } },
    { id: "tram", way: "tram", cars: ["tram4nose", ...CAR, ...CAR, ...CAR, "tram4nose"], gap: 12, pace: 0.014, back: true, name: { en: "Tram 4-6", hu: "4-6-os villamos" }, say: { en: "Still passing. Please be patient.", hu: "Még mindig jön. Kis türelmet." } },
    { id: "boat", way: "river", cars: ["boat"], gap: 0, pace: 0.006, back: true, wake: true, burst: "rain", name: { en: "Sightseeing boat", hu: "Városnéző hajó" }, say: { en: "The Parliament is on your left. On the way back, on your right.", hu: "Balra a Parlament. Visszafelé majd jobbra lesz." } },
  ];

  const ids = [...SCENERY, ...Object.values(GUESTS).flat(), ...LINES].filter((q) => q.id && !q.when).map((q) => q.id);
  window.PESTI = { scenery: SCENERY, guests: GUESTS, lines: LINES, all: [...new Set(ids)] };
})();
