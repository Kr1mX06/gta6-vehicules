/* ch_vraies.h - "Vraies voitures" : modeles reels poses a la place d'une voiture du jeu (archives vehicles_cars_super / hyper / sport.rpf) */
static void a_vreal(int a)
{
    static const u64 K[] = { 0xeaaf21f38026627dull /* coquette */, 0xf061c09618df81f2ull /* comet7 */, 0xb6d4dcd1e5accbe0ull /* vitello */, 0xc5dfeb180225a12aull /* tempesta */,
        0x53a3f4ae497e0c3bull /* furia */, 0xfc18ef4cce88602dull /* italirsx */, 0xe2db600c92ac9f01ull /* zorrusso */, 0x9132b1fa6b156c7cull /* emerus */, 0x98616824b640027aull /* thrax */,
        0x910b1f8191b0be04ull /* jugular */, 0x503d4b6178ed53ffull /* schafter3 */ };
    for (int i = 0; i < (int)NEL(D_VEH); i++) if (D_VEH[i].k == K[a]) { a_spawn(i); return; }
}
static const mi I_VREAL[] = {
    SEC("ALLEMANDES"), AC("BMW i8", a_vreal, 0, "Remplace la Coquette."), AC("Porsche 911 Carrera S Cabriolet", a_vreal, 1, "Remplace la Comet S2 Cabrio."), AC("Audi RS6 Avant GT", a_vreal, 9, "Remplace la Jugular."), AC("BMW M5 Touring", a_vreal, 10, "Remplace la Schafter V12."),
    SEC("ITALIENNES"), AC("Lamborghini Aventador", a_vreal, 2, "Remplace la Vitello."), AC("Lamborghini Huracán Performante", a_vreal, 3, "Remplace la Tempesta."), AC("Ferrari F8 Tributo", a_vreal, 4, "Remplace la Furia."), AC("Ferrari SF90 XX Stradale", a_vreal, 5, "Remplace l'Itali RSX."), AC("Pagani Huayra BC", a_vreal, 6, "Remplace la Zorrusso."),
    SEC("ANGLAISE ET FRANÇAISE"), AC("McLaren Senna", a_vreal, 7, "Remplace l'Emerus."), AC("Bugatti Divo", a_vreal, 8, "Remplace la Thrax.") };
