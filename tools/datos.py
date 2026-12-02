"""Datos de juego de «El Reinado del Terror» tal y como vienen en el libro (Apéndice A e Investigadores pregenerados).
Lo que el libro no da sale de las reglas: PM = POD/5. Las armas de chispa disparan una vez cada 4 asaltos (se indica en la descripción)."""

# arma: (nombre, habilidad, %, daño, alcance_m, disparos_por_turno, munición, suma_BD, avería)
PELEA = ("Desarmado", "Combatir (Pelea)", None, "1D3", 0, 1, 0, True, None)
MOSQUETE = ("Mosquete de chispa", "Armas de fuego (Fusil)", None, "1D10+4", 60, 1, 1, False, 95)
BAYONETA = ("Bayoneta", "Combatir (Lanza)", None, "1D8+1", 0, 1, 0, True, None)
PISTOLA = ("Pistola de chispa", "Armas de fuego (Arma corta)", None, "1D6+1", 10, 1, 1, False, 95)
ROPERA = ("Espada ropera", "Combatir (Espada)", None, "1D6+1", 0, 1, 0, True, None)
SABLE = ("Sable de caballería", "Combatir (Espada)", None, "1D8+1", 0, 1, 0, True, None)
GARRA_GUL = ("Garras", "Combatir (Pelea)", None, "1D6", 0, 3, 0, True, None)
MORDISCO_GUL = ("Morder y retener (maniobra)", "Combatir (Pelea)", None, "1D4", 0, 1, 0, False, None)

ACTORES = [
    # ---------------- investigadores pregenerados (junio de 1789) ----------------
    dict(slug="renault", nombre="Thierry Renault", tipo="character", carpeta="Investigadores", pag=124,
         car=dict(str=65, con=80, siz=60, dex=55, app=65, int=75, pow=80, edu=80), pv=14, suerte=60, mov=8, bd="+1D4", corp=1,
         edad=34, ocupacion="Serjant (sargento)",
         hab={"Armas de fuego (Arma corta)": 90, "Armas de fuego (Fusil)": 65, "Combatir (Espada)": 70, "Combatir (Pelea)": 50, "Crédito": 30,
              "Derecho": 55, "Descubrir": 65, "Equitación": 50, "Escuchar": 55, "Esquivar": 50, "Intimidar": 40, "Lanzar": 25, "Orientarse": 40,
              "Otras lenguas (Latín)": 45, "Persuasión": 60, "Primeros auxilios": 30, "Psicología": 15, "Saltar": 25, "Seguir rastros": 20,
              "Sigilo": 30, "Supervivencia": 40, "Trepar": 30},
         armas=[PELEA, PISTOLA, SABLE], equipo=["Uniforme del ejército real", "Pólvora y munición"],
         lema="Sargento prudente y condecorado, fiel al capitán Malon. Ancho de espaldas, con sobrepeso y pelo canoso.",
         trasfondo=[("Ideología/Creencias", "Opinas que la monarquía de Luis XVI debería sustituirse por una monarquía constitucional, a imitación del modelo inglés, de modo que un parlamento electo pueda frenar el poder absoluto del rey. Por supuesto, dicho parlamento debería estar compuesto por aquellos mejor preparados para guiar al pueblo gracias a sus derechos de nacimiento y su posición social: la aristocracia."),
                    ("Allegados", "Adoras a tu esposa Marguerite, que ha logrado salir adelante con poco más que nada. Ahora comparte tu prosperidad y recientemente ha dado luz a dos hijas, a las que consientes todos sus caprichos."),
                    ("Rasgos", "Eres prudente, sigues a rajatabla las órdenes del capitán Malon y has sido condecorado por tu sensatez a la hora de liderar a las tropas."),
                    ("Lesiones y cicatrices", "Tienes una herida de bala a medio curar en la mejilla izquierda (un recuerdo de las escaramuzas contra los neerlandeses).")],
         companeros=[("Beaumains", "Trabajador, pero es imposible saber lo que está pensando."),
                     ("Dupois", "A pesar de sus problemas con la bebida, es de absoluta confianza cuando está sobrio. La muerte de su esposa ha sido un duro golpe para él."),
                     ("Pressi", "Un joven romántico que algún día conseguirá que lo maten. Tendremos suerte si no nos arrastra a todos a la tumba."),
                     ("Babin", "Un soldado fiel y leal. Desde que resultó herido en combate, hace labores de mensajero."),
                     ("Hugel", "Explorador, saqueador y proveedor de primera, pero un soldado terrible.")]),
    dict(slug="beaumains", nombre="Michel Beaumains", tipo="character", carpeta="Investigadores", pag=125,
         car=dict(str=90, con=50, siz=80, dex=50, app=45, int=70, pow=60, edu=60), pv=13, suerte=50, mov=8, bd="+1D6", corp=2,
         edad=29, ocupacion="Soldat (soldado)",
         hab={"Armas de fuego (Fusil)": 55, "Charlatanería": 50, "Combatir (Lanza)": 75, "Combatir (Pelea)": 80, "Crédito": 20, "Derecho": 25,
              "Descubrir": 55, "Equitación": 50, "Escuchar": 35, "Esquivar": 50, "Historia": 35, "Intimidar": 20, "Lanzar": 45, "Mecánica": 20,
              "Naturaleza": 50, "Otras lenguas (Latín)": 12, "Persuasión": 50, "Primeros auxilios": 60, "Psicología": 20, "Saltar": 30,
              "Seguir rastros": 60, "Sigilo": 20},
         armas=[PELEA, MOSQUETE, BAYONETA], equipo=["Uniforme del ejército real", "Pólvora y munición"],
         lema="Soldado inteligente y leal, revolucionario en secreto. Alto y delgado, tuerto; se encorva para no destacar.",
         trasfondo=[("Ideología/Creencias", "La situación actual de Francia es lamentable. Si ha de recuperar su gloria pasada, es preciso que el tercer estado (el pueblo llano) desafíe la monarquía absoluta de Luis XVI. Y si quienes ostentan el poder se niegan a compartirlo, quizá sea necesario recurrir a la violencia. Como firme partidario de Rousseau, crees que el pueblo de Francia solo será realmente libre si se gobierna a sí mismo. Procuras no airear esta opinión en el cuartel; de hecho, solo te alistaste para poder cuidar de tu anciano padre y evitar que muriese de inanición. No obstante, sí estás dispuesto a debatir sobre política con personas de tu confianza."),
                    ("Allegados", "Cuidas de tu anciano padre, Remi, un sencillo granjero que ha quedado lisiado tras una vida de arduo trabajo. Has conseguido que deje Nanterre y se traslade para vivir contigo en París. Sin tu ayuda, moriría pronto."),
                    ("Rasgos", "Inteligente, leal, con opiniones políticas fundamentadas y buen ojo para cazar cualquier oportunidad."),
                    ("Lesiones y cicatrices", "Perdiste un ojo en una pelea de bar en Charenton, uno de los distritos periféricos de París (conocido, ante todo, por su manicomio). La «gente» dice que todo el barrio está loco.")],
         companeros=[("Sargento Renault", "Es un buen hombre, pero por desgracia sigue órdenes de las personas equivocadas."),
                     ("Dupois", "Un viejo campesino cascarrabias que se niega a ver las carencias de su rey."),
                     ("Pressi", "Alegre y de carácter agradable, pero persigue una causa perdida."),
                     ("Babin", "Es un crédulo por seguir confiando en la monarquía. Tiene cerebro, pero se niega a usarlo."),
                     ("Hugel", "Un prudente bretón y, como todos los bretones, un camarada de la causa revolucionaria.")]),
    dict(slug="dupois", nombre="Jean Dupois", tipo="character", carpeta="Investigadores", pag=126,
         car=dict(str=80, con=90, siz=70, dex=45, app=40, int=60, pow=55, edu=40), pv=16, suerte=55, mov=8, bd="+1D4", corp=1,
         edad=49, ocupacion="Soldat (soldado)",
         hab={"Armas de fuego (Fusil)": 60, "Cerrajería": 55, "Combatir (Lanza)": 30, "Combatir (Pelea)": 85, "Conducir carruajes": 50, "Crédito": 20,
              "Descubrir": 45, "Equitación": 50, "Escuchar": 55, "Esquivar": 40, "Intimidar": 55, "Juego de manos": 60, "Lanzar": 60, "Mecánica": 25,
              "Nadar": 40, "Persuasión": 15, "Primeros auxilios": 30, "Psicología": 20, "Saltar": 20, "Sigilo": 70, "Trepar": 20},
         armas=[PELEA, ("Cuchillo de carnicero", "Combatir (Pelea)", None, "1D4+2", 0, 1, 0, True, None), MOSQUETE, BAYONETA],
         equipo=["Uniforme del ejército real", "Pólvora y munición", "Bota de vino"],
         lema="Viejo soldado raso de la Gascuña, arisco, terco y monárquico devoto. Rostro marcado por la viruela.",
         trasfondo=[("Descripción personal", "Eres arisco y terco como una mula y procedes de una familia de campesinos de la Gascuña. Hace 25 años te alistaste en el ejército para huir de una vida de monotonía y sacrificio en los campos. Tu carácter hosco y tus problemas con la bebida han conseguido que nunca hayas dejado de ser un soldado raso. Sin embargo, cuando estás sobrio, sabes cómo obedecer órdenes."),
                    ("Ideología/Creencias", "Eres un devoto monárquico que cree en el derecho divino del rey de Francia. No tienes tiempo para andar con tonterías revolucionarias."),
                    ("Allegados", "La única persona a la que has amado en la vida, tu esposa Sylvie, con la que contrajiste matrimonio hace dos décadas, falleció el año pasado. Murió de cólera a causa de los efluvios que emanaban del cementerio de los Santos Inocentes, donde la tierra está saturada de cadáveres. Tu carácter te impide forjar nuevas amistades. De hecho, prefieres la compañía de los animales a la de los hombres."),
                    ("Rasgos", "Cuando has tomado una decisión, nada puede hacerte dudar. Aún no eres viejo, pero te comportas como si lo fueras. Ya decía tu madre que habías nacido siendo un anciano."),
                    ("Lesiones y cicatrices", "Tienes el rostro marcado por la viruela, enfermedad que contrajiste durante la infancia.")],
         companeros=[("Sargento Renault", "Un buen superior, se ha ganado tu respeto."), ("Beaumains", "Loco y peligroso."),
                     ("Pressi", "Un jovenzuelo idiota."), ("Babin", "Tan optimista que dan ganas de tirarse de los pelos."),
                     ("Hugel", "Nunca regatees con él.")]),
    dict(slug="pressi", nombre="Christophe Pressi", tipo="character", carpeta="Investigadores", pag=127,
         car=dict(str=65, con=50, siz=60, dex=70, app=85, int=50, pow=55, edu=70), pv=11, suerte=60, mov=9, bd="+1D4", corp=1,
         edad=20, ocupacion="Soldat (soldado)",
         hab={"Armas de fuego (Fusil)": 85, "Arte/Artesanía (Canto)": 70, "Charlatanería": 20, "Ocultismo": 30, "Combatir (Espada)": 70,
              "Combatir (Lanza)": 20, "Combatir (Pelea)": 60, "Crédito": 20, "Descubrir": 65, "Encanto": 55, "Equitación": 70, "Escuchar": 75,
              "Esquivar": 50, "Lanzar": 35, "Mecánica": 15, "Otras lenguas (Latín)": 35, "Primeros auxilios": 30, "Psicología": 20, "Saltar": 70,
              "Sigilo": 50, "Trepar": 60},
         armas=[PELEA, MOSQUETE, BAYONETA, ROPERA], equipo=["Uniforme del ejército real", "Pólvora y munición"],
         lema="Joven soldado apuesto, galante y temerario, enamorado de Melodie Benoit.",
         trasfondo=[("Descripción personal", "Aunque naciste en una familia de campesinos, el abate local te adoptó y educó para vestir el hábito algún día. Cuando quedó patente que tu naturaleza apasionada, en combinación con un porte apuesto y galante, no era la más adecuada para servir al Señor, tu patrón te aseguró un puesto en el ejército. Crees estar destinado a grandes cosas, pero tu posición social te impide ascender a los rangos de oficial. No obstante, por lo que dicen Thierry y Michel, los tiempos están cambiando. Sueñas con llegar a capitán o coronel, mejor incluso: ¡saluden al general Pressi, que alcanzó la gloria con sus audaces y temerarias hazañas!"),
                    ("Ideología/Creencias", "Crees en el amor y el romance por encima de todas las cosas."),
                    ("Allegados", "Amas a la joven Melodie. Su padre, el conde Benoit, es un hombre orgulloso que te desprecia a causa de tu posición social y no te considera un candidato digno para desposar a su hija. Os dirigís alguna mirada cuando vais a misa los domingos."),
                    ("Rasgos", "Apuesto, galante, carismático y apasionado, haces las cosas al momento. Las consideraciones vienen más tarde, si es que llegan."),
                    ("Lesiones y cicatrices", "Tu cuerpo no tiene cicatriz alguna, pero tu corazón seguirá roto a menos que Melodie logre sanarlo.")],
         companeros=[("Sargento Renault", "Sigue las normas a rajatabla, pero carece de aspiraciones que lo impulsen a alcanzar la gloria."),
                     ("Beaumains", "Un hombre interesante, sin duda, con ideas peculiares acerca de la igualdad."),
                     ("Dupois", "Una figura trágica digna de lástima. ¿Quién podría culparlo por buscar consuelo en la bebida?"),
                     ("Babin", "Un romántico empedernido que desprende joie de vivre por los cuatro costados a pesar de tener una mano de madera."),
                     ("Hugel", "Siempre está dispuesto a escuchar las penas ajenas, pero su corazón se vuelve de piedra cuando le pides dinero.")]),
    dict(slug="babin", nombre="Étienne Babin", tipo="character", carpeta="Investigadores", pag=128,
         car=dict(str=65, con=55, siz=75, dex=50, app=70, int=60, pow=70, edu=50), pv=13, suerte=50, mov=7, bd="+1D4", corp=1,
         edad=39, ocupacion="Sapeur d'infanterie (zapador de infantería)",
         hab={"Armas de fuego (Arma corta)": 55, "Armas de fuego (Artillería)": 55, "Charlatanería": 50, "Combatir (Hacha)": 60, "Combatir (Pelea)": 60,
              "Crédito": 25, "Descubrir": 55, "Equitación": 40, "Escuchar": 20, "Esquivar": 30, "Historia": 35, "Intimidar": 40, "Lanzar": 45,
              "Mecánica": 50, "Naturaleza": 50, "Otras lenguas (Latín)": 15, "Persuasión": 50, "Primeros auxilios": 40, "Psicología": 40,
              "Saltar": 45, "Seguir rastros": 60, "Sigilo": 20, "Trepar": 30},
         armas=[PELEA, ("Pistola de mecha", "Armas de fuego (Arma corta)", None, "1D6+1", 10, 1, 1, False, 95),
                ("Hacha de zapador", "Combatir (Hacha)", None, "1D8", 0, 1, 0, True, None)],
         equipo=["Uniforme de zapador", "Mano de madera"],
         lema="Antiguo artillero con una mano de madera, bon vivant y monárquico. Ancho, robusto y atractivo.",
         trasfondo=[("Descripción personal", "Eres un hombre ancho, robusto y atractivo que desprende joie de vivre. Trabajabas como artillero hasta que perdiste la mano izquierda cuando una carga de pólvora estalló prematuramente e impactó contra ella. Tu aspecto gallardo y porte militar han evitado que seas expulsado del ejército. En su lugar, te alejaron del campo de batalla nombrándote zapador de infantería, por lo que ahora realizas tareas de centinela, transmites mensajes y encabezas los desfiles."),
                    ("Ideología/Creencias", "El ejército ha cuidado de ti y eres un devoto monárquico, ¡a mucha honra! Si alguien tiene que ser el rey, ¡que le aproveche! Total, no se puede hacer nada al respecto. ¿A quién le importa? Es mejor comer, beber y disfrutar de la vida."),
                    ("Allegados", "Adoptaste a un muchacho huérfano que trabajaba como artillero (César) y desde entonces has invertido tus ahorros en ofrecerle unos estudios y enviarlo a la universidad. El chico está completando su formación como médico en Montpellier. Estás extremadamente orgulloso de él, pero lo echas mucho de menos."),
                    ("Rasgos", "Extrovertido, entusiasta y un bon vivant que ve el lado bueno de todo y de todos. Esto hace que los más cínicos te tachen de necio. Sin embargo, tu aspecto y trato agradables te han granjeado el puesto que ahora ocupas. ¿Quién es el necio ahora?"),
                    ("Lesiones y cicatrices", "Tu mano izquierda ha sido sustituida por una prótesis de madera y has perdido parte de tu capacidad auditiva como consecuencia de tu trabajo como artillero (Escuchar y Sigilo). Has aprendido a cargar una pistola de mecha a una velocidad sorprendente.")],
         companeros=[("Sargento Renault", "La nobleza de la sangre siempre sale a relucir."),
                     ("Beaumains", "Piensa demasiado en el futuro y se olvida del presente. Como sueles decir, «hoy lo veo, pero en mañana poco creo»."),
                     ("Dupois", "Ha sufrido lo suyo, pero va siendo hora de que pase página."),
                     ("Pressi", "Es guapo y consciente de ello. Su carácter temerario será su perdición."),
                     ("Hugel", "Un día sin vino es como un día sin sol para él.")]),
    dict(slug="hugel", nombre="Joseph Hugel (Martine Hugel)", tipo="character", carpeta="Investigadores", pag=129,
         car=dict(str=55, con=75, siz=50, dex=60, app=50, int=70, pow=70, edu=20), pv=12, suerte=60, mov=9, bd="0", corp=0,
         edad=27, ocupacion="Vivandier (proveedor del ejército)",
         hab={"Armas de fuego (Fusil)": 30, "Arte/Artesanía (Cocina)": 70, "Combatir (Lanza)": 20, "Combatir (Pelea)": 60, "Conducir carruajes": 30,
              "Crédito": 20, "Descubrir": 70, "Disfrazarse": 65, "Encanto": 50, "Equitación": 30, "Escuchar": 55, "Esquivar": 40, "Juego de manos": 70,
              "Lanzar": 40, "Mecánica": 15, "Persuasión": 70, "Primeros auxilios": 50, "Psicología": 45, "Saltar": 55, "Sigilo": 70, "Trepar": 40},
         armas=[PELEA, MOSQUETE, BAYONETA], equipo=["Uniforme del ejército real", "Bolsa con provisiones y herramientas"],
         lema="Martine Hugel, bretona, se hace pasar por su marido Joseph para servir como vivandier. Pequeña, recia y morena.",
         trasfondo=[("Especial", "Tu verdadero nombre es Martine Hugel, aunque en estos momentos te estás haciendo pasar por tu marido. Joseph trabajaba como vivandier en el ejército, un soldado encargado de conseguir provisiones para las tropas. Cayó herido y tú te encargaste de cuidarlo mientras se recuperaba. Invertisteis todos vuestros ahorros en su cuidado, pero no sirvió de nada, puesto que al final hubo que amputarle una pierna. Fue entonces cuando se te ocurrió la idea de suplantarlo. Joseph informaría de estar listo para volver al servicio activo y pediría el traslado a un nuevo regimiento. Luego, solo tendrías que ocupar su lugar disfrazada de soldado. Tu hermana Térèse te acompaña haciéndose pasar por tu esposa."),
                    ("Ideología/Creencias", "Como todo buen bretón, te opones a la monarquía. Te encantaría ver que tu querida Bretaña vuelve a ser independiente, un derecho que perdió durante la «Guerra Loca» que libró contra Francia en 1488."),
                    ("Allegados", "Adoras a tu marido cojo (Joseph) y a tu hermana (Térèse), siempre llena de alegría."),
                    ("Rasgos", "Eres una regateadora nata, buena cocinera y siempre sabes dónde obtener provisiones. Por supuesto, también sabes cómo mantener tu disfraz."),
                    ("Lesiones y cicatrices", "No tienes heridas ni cicatrices. Procuras mantenerte alejada de otros bretones, no sea que alguno de ellos conozca al verdadero Joseph Hugel (que debería tener una pierna de madera).")],
         companeros=[("Sargento Renault", "Un hombre inteligente que aprecia tu valía."),
                     ("Beaumains", "Un revolucionario que comparte tus ideas acerca de la necesidad de un nuevo orden."),
                     ("Dupois", "Puede que sea más terco que una mula, pero lamentas la muerte de su esposa."),
                     ("Pressi", "Joven, galante y romántico. ¡Sus pequeños escarceos amorosos son tan adorables!"),
                     ("Babin", "Es alegre y optimista, pero no tiene un pelo de tonto. Muestra una dedicación absoluta por su hijo adoptivo (César).")]),

    # ---------------- Primera Parte: 1789 ----------------
    dict(slug="pueblo-llano", nombre="Pueblo llano", tipo="npc", carpeta="París, 1789", lema="Espías o inocentes", generico=True,
         car=dict(str=60, con=50, siz=55, dex=50, app=50, int=40, pow=60, edu=40), pv=10, cor=60, bd="0", corp=0, mov=8,
         hab={"Combatir (Pelea)": 40, "Esquivar": 25, "Descubrir": 35, "Escuchar": 35, "Naturaleza": 30, "Trato con animales": 35, "Lengua propia (Francés)": 40},
         armas=[PELEA], texto="<b>Equipo:</b> herramientas de uso habitual, ropa de uso habitual."),
    dict(slug="aristocrata", nombre="Aristócrata", tipo="npc", carpeta="París, 1789", lema="Nobles y aduladores", generico=True,
         car=dict(str=40, con=45, siz=50, dex=50, app=65, int=60, pow=40, edu=70), pv=9, cor=40, bd="0", corp=0, mov=8,
         hab={"Combatir (Pelea)": 30, "Combatir (Espada)": 30, "Esquivar": 25, "Arte/Artesanía (Danza)": 40, "Crédito": 50, "Encanto": 35, "Persuasión": 50,
              "Lengua propia (Francés)": 70, "Otras lenguas (Latín)": 20},
         armas=[PELEA, ROPERA], texto="<b>Equipo:</b> espada ropera (solo hombres), ropa de vestir, peluca empolvada."),
    dict(slug="soldado", nombre="Soldado", tipo="npc", carpeta="París, 1789", lema="Defensores de Francia", generico=True,
         car=dict(str=65, con=60, siz=65, dex=50, app=45, int=50, pow=50, edu=60), pv=12, cor=50, bd="+1D4", corp=1, mov=8,
         hab={"Combatir (Pelea)": 50, "Armas de fuego (Fusil)": 50, "Combatir (Lanza)": 50, "Esquivar": 25, "Descubrir": 30, "Escuchar": 30, "Intimidar": 35,
              "Primeros auxilios": 40, "Sigilo": 30, "Supervivencia": 25, "Trepar": 40, "Lengua propia (Francés)": 50},
         armas=[PELEA, MOSQUETE, BAYONETA], texto="<b>Equipo:</b> mosquete con bayoneta, pólvora, munición, uniforme militar. El mosquete dispara una vez cada 4 asaltos."),
    dict(slug="malon", nombre="Capitán Louis Malon", tipo="npc", carpeta="París, 1789", lema="41 años, militar de carrera",
         car=dict(str=60, con=70, siz=70, dex=45, app=65, int=75, pow=70, edu=70), pv=14, cor=70, bd="+1D4", corp=2, mov=7, edad=41,
         ocupacion="Capitán del ejército real",
         hab={"Combatir (Pelea)": 70, "Armas de fuego (Arma corta)": 80, "Combatir (Espada)": 70, "Esquivar": 30, "Crédito": 60, "Derecho": 30,
              "Descubrir": 65, "Equitación": 70, "Historia (Militar)": 40, "Intimidar": 60, "Orientarse": 50, "Persuasión": 55,
              "Lengua propia (Francés)": 70, "Otras lenguas (Alemán)": 35, "Otras lenguas (Español)": 20},
         armas=[PELEA, PISTOLA, SABLE], texto="<b>Equipo:</b> pistola de chispa, sable, uniforme militar, caballo.", seccion=("h3", "Capitán Louis Malon")),
    dict(slug="rigault", nombre="Doctor Lucien Rigault", tipo="npc", carpeta="París, 1789", lema="47 años, físico",
         car=dict(str=50, con=45, siz=80, dex=40, app=50, int=90, pow=85, edu=80), pv=12, cor=57, bd="+1D4", corp=1, mov=7, edad=47,
         ocupacion="Físico",
         hab={"Combatir (Pelea)": 40, "Armas de fuego (Arma corta)": 30, "Esquivar": 20, "Ciencia (Farmacología)": 55, "Ocultismo": 20, "Crédito": 55,
              "Escuchar": 60, "Medicina": 60, "Primeros auxilios": 80, "Lengua propia (Francés)": 80, "Otras lenguas (Latín)": 65, "Otras lenguas (Español)": 35},
         armas=[PELEA, PISTOLA, ("Escalpelo", "Combatir (Pelea)", 60, "1D4", 0, 1, 0, True, None)],
         texto="<b>Equipo:</b> instrumental médico, pistola de chispa, escalpelo.", seccion=("h3", "Doctor Lucien Rigault")),
    dict(slug="zann", nombre="Dietrich Zann", tipo="npc", carpeta="París, 1789", lema="29 años, violinista maldito",
         car=dict(str=45, con=60, siz=30, dex=70, app=60, int=80, pow=35, edu=45), pv=9, cor=19, bd="-1", corp=-1, mov=9, edad=29,
         ocupacion="Violinista",
         hab={"Combatir (Pelea)": 30, "Esquivar": 35, "Arte/Artesanía (Composición)": 150, "Arte/Artesanía (Violín)": 70, "Escuchar": 75,
              "Mitos de Cthulhu": 16, "Otras lenguas (Alemán)": 45, "Lengua propia (Francés)": 30},
         armas=[PELEA], texto="<b>Equipo:</b> violín.", seccion=("h3", "Dietrich Zann")),
    dict(slug="celine", nombre="Céline Bessette", tipo="npc", carpeta="París, 1789", lema="33 años, leal cortesana",
         car=dict(str=55, con=60, siz=60, dex=50, app=65, int=45, pow=70, edu=45), pv=12, cor=70, bd="0", corp=0, mov=7, edad=33,
         ocupacion="Cortesana",
         hab={"Combatir (Pelea)": 60, "Esquivar": 25, "Arte/Artesanía (Danza)": 55, "Charlatanería": 60, "Disfrazarse": 30, "Encanto": 70, "Escuchar": 35,
              "Primeros auxilios": 50, "Otras lenguas (Alemán)": 20, "Lengua propia (Francés)": 45},
         armas=[PELEA, ("Cuchillo", "Combatir (Pelea)", 35, "1D4+1", 0, 1, 0, True, None)],
         texto="<b>Equipo:</b> cuchillo, cosméticos, perfumes.", seccion=("h3", "Céline Bessette")),
    dict(slug="guillaume", nombre="El gul que antaño fuera Guillaume", tipo="creature", carpeta="Criaturas", lema="80 años, gul patriota",
         car=dict(str=85, con=85, siz=60, dex=75, int=70, pow=75), pv=14, cor=0, bd="+1D4", corp=1, mov=9,
         hab={"Combatir (Pelea)": 40, "Esquivar": 40, "Cavar": 75, "Descubrir": 50, "Escuchar": 70, "Olfato": 65, "Saltar": 75, "Sigilo": 70, "Trepar": 85,
              "Lengua propia (Francés)": 50, "Otras lenguas (Gul)": 50},
         armas=[GARRA_GUL, MORDISCO_GUL], san_perdida=("0", "1D6"),
         notas="Ataques por asalto: 3 (garra o mordisco). <b>Enfermedad:</b> si las heridas de sus garras no se tratan, pueden infectarse. "
               "<b>Morder y retener (maniobra):</b> si acierta con el mordisco, deja de atacar con las garras y abraza a la víctima, causando 1D4 de daño "
               "automático por asalto; liberarse exige una tirada enfrentada de FUE. <b>Armadura:</b> las armas de fuego y los proyectiles causan la mitad "
               "del daño obtenido (redondeando hacia abajo).",
         seccion=("h3", "El gul que antaño fuera Guillaume")),
    dict(slug="lacayo", nombre="Lacayo de Fenalik", tipo="npc", carpeta="París, 1789", lema="Matones", generico=True,
         car=dict(str=70, con=65, siz=70, dex=55, app=30, int=45, pow=40, edu=30), pv=13, cor=15, bd="+1D4", corp=1, mov=8,
         hab={"Combatir (Pelea)": 70, "Combatir (Látigo)": 50, "Esquivar": 27, "Descubrir": 35, "Escuchar": 35, "Intimidar": 45,
              "Otras lenguas (Alemán)": 30, "Lengua propia (Francés)": 20},
         armas=[PELEA, ("Cuchillo", "Combatir (Pelea)", 70, "1D4+2", 0, 1, 0, True, None), ("Látigo", "Combatir (Látigo)", 50, "1D3+1D2", 0, 1, 0, False, None)],
         texto="<b>Equipo:</b> látigo, cuchillo, porra."),
    dict(slug="fenalik", nombre="Conde Fenalik", tipo="creature", carpeta="Criaturas", lema="Vampiro seminmortal",
         car=dict(str=160, con=70, siz=95, dex=80, app=75, int=85, pow=70, edu=99), pv=16, cor=0, bd="+2D6", corp=3, mov=10,
         hab={"Esquivar": 70, "Charlatanería": 95, "Ocultismo": 35, "Descubrir": 70, "Escuchar": 85, "Historia": 70, "Persuasión": 75, "Saltar": 70,
              "Seguir rastros (Oler sangre)": 83, "Sigilo": 80, "Trepar": 95, "Otras lenguas (Alemán)": 65, "Lengua propia (Francés)": 80,
              "Otras lenguas (Inglés)": 35, "Otras lenguas (Italiano)": 60, "Otras lenguas (Latín)": 75, "Otras lenguas (Ruso)": 65, "Otras lenguas (Turco)": 75},
         armas=[("Mordisco", "Combatir (Pelea)", 80, "1D4", 0, 1, 0, False, None), ("Garra", "Combatir (Pelea)", 80, "1D4", 0, 1, 0, True, None)],
         san_perdida=("1", "1D8"),
         notas="Mov 10 (14 en forma de lobo). Cuando sus PV llegan a 0 se convierte en humo al final del asalto y regenera 1 PV por asalto; si se le atraviesa "
               "el corazón con una estaca cuando sus PV están a 0, muere y queda reducido a cenizas. <b>Cambio de forma</b> (niebla, murciélago, tigre, lobo…; "
               "1 asalto). <b>Regeneración:</b> 1 PV por asalto salvo bajo luz solar directa. <b>Aversión a la luz del sol</b> (salvo con el Simulacro de "
               "Sedefkar) y <b>al ajo</b> (un nivel más de dificultad y un dado de penalización). <b>Conexión con el Simulacro:</b> lo que dañe la estatua "
               "le daña. <b>Mordisco:</b> si hace daño, mantenerlo le permite chupar 2D10 FUE por asalto. <b>Garra:</b> ganando una tirada enfrentada de PM "
               "roba 1D3 PM. <b>Mirada:</b> ganando una tirada enfrentada de POD hipnotiza (INT cada asalto para salir si la orden es autodestructiva). "
               "<b>Armadura:</b> 10 puntos si lleva el Simulacro de Sedefkar. Ver transformarse cuesta 1/1D6 de Cordura la primera vez.",
         seccion=("h3", "Conde Fenalik")),
    dict(slug="protovampiro", nombre="Protovampiro", tipo="creature", carpeta="Criaturas", lema="La progenie de Fenalik", generico=True,
         car=dict(str=80, con=85, siz=52, dex=70, int=25, pow=52), pv=13, cor=0, bd="+1D4", corp=1, mov=10,
         hab={"Combatir (Pelea)": 50, "Esquivar": 35, "Saltar": 40, "Seguir rastros (Oler sangre)": 75, "Sigilo": 65, "Trepar": 85},
         armas=[PELEA, ("Sujetar y morder (maniobra)", "Combatir (Pelea)", 50, "1D3", 0, 1, 0, False, None)], san_perdida=("1", "1D6"),
         texto="Fenalik creó a estos protovampiros a partir de víctimas moribundas y prácticamente desangradas: poco más que crueles desalmados "
               "sedientos de sangre, los leales perros de presa del conde. Ven en la oscuridad total y se comunican con gruñidos y aullidos.",
         notas="<b>Sujetar y morder:</b> con la víctima agarrada, roba 2D10 FUE por asalto. <b>Invulnerabilidad:</b> regenera 1 PV por asalto salvo armas "
               "encantadas, hechizos o éxitos Extremos de ciertas armas; inmune a cruces y agua bendita. <b>Puntos débiles:</b> un éxito Extremo con arma "
               "perforante de madera (estaca) o de corte grande (decapitación) lo destruye; el fuego y la luz solar le hacen daño permanente; el ajo impone "
               "un dado de penalización y una tirada de POD para no retirarse (contacto directo: 1D3 de daño permanente)."),

    # ---------------- Segunda Parte: 1794 ----------------
    dict(slug="guillotinado", nombre="Guillotinado", tipo="creature", carpeta="Criaturas", lema="Víctimas del Terror resucitadas", generico=True,
         car=dict(str=80, con=80, siz=65, dex=35, pow=5), pv=14, cor=0, bd="+1D4", corp=1, mov=6,
         hab={"Combatir (Pelea)": 30, "Movimiento tambaleante": 90}, armas=[PELEA], san_perdida=("0", "1D8"),
         notas="Ignoran el daño salvo en la cabeza (un dado de penalización a los ataques localizados en ella); las heridas graves en el cuerpo les cuestan "
               "una extremidad. No esquivan."),
    dict(slug="gul-banquete", nombre="Gul del banquete", tipo="creature", carpeta="Criaturas", lema="Sibaritas subterráneos", generico=True,
         car=dict(str=80, con=65, siz=65, dex=65, int=65, pow=65), pv=13, cor=0, bd="+1D4", corp=1, mov=9,
         hab={"Combatir (Pelea)": 40, "Esquivar": 40, "Descubrir": 50, "Escuchar": 70, "Saltar": 75, "Sigilo": 70, "Trepar": 85,
              "Lengua propia (Francés)": 50, "Otras lenguas (Gul)": 50},
         armas=[GARRA_GUL, MORDISCO_GUL], san_perdida=("0", "1D6"),
         notas="Ataques por asalto: 3 (garra o mordisco). Enfermedad y Morder y retener como el gul Guillaume. Las armas de fuego y los proyectiles causan la "
               "mitad del daño."),
    dict(slug="revolucionario", nombre="Revolucionario", tipo="npc", carpeta="París, 1794", lema="Servidores de la República", generico=True,
         car=dict(str=50, con=50, siz=55, dex=50, app=55, int=50, pow=50, edu=40), pv=11, cor=50, bd="0", corp=0, mov=7,
         hab={"Combatir (Pelea)": 50, "Combatir (Aperos)": 50, "Esquivar": 25, "Derecho": 10, "Descubrir": 35, "Escuchar": 30, "Intimidar": 40,
              "Lengua propia (Francés)": 40},
         armas=[PELEA, ("Aperos de labranza", "Combatir (Aperos)", 50, "1D6", 0, 1, 0, True, None)],
         texto="<b>Equipo:</b> aperos de labranza, lazo tricolor, gorro frigio de color rojo."),
    dict(slug="criado", nombre="Criado de Rigault", tipo="npc", carpeta="París, 1794", lema="El fiel servicio de Rigault", generico=True,
         car=dict(str=50, con=50, siz=55, dex=60, app=60, int=65, pow=55, edu=60), pv=10, cor=60, bd="0", corp=0, mov=8,
         hab={"Combatir (Pelea)": 30, "Esquivar": 30, "Arte/Artesanía (Cocina)": 45, "Contabilidad": 25, "Descubrir": 30, "Escuchar": 30,
              "Lengua propia (Francés)": 60},
         armas=[PELEA], texto="<b>Equipo:</b> herramientas domésticas, utensilios de cocina."),
    dict(slug="heron", nombre="Louis Julien Simon Héron", tipo="npc", carpeta="París, 1794", lema="48 años, maestro espía paranoico",
         car=dict(str=70, con=80, siz=55, dex=60, app=50, int=70, pow=60, edu=60), pv=13, cor=43, bd="+1D4", corp=1, mov=9, edad=48, armadura=1,
         ocupacion="Cabecilla de la policía secreta (Porteurs d'Ordres)",
         hab={"Armas de fuego (Arma corta)": 70, "Armas de fuego (Fusil)": 75, "Combatir (Pelea)": 70, "Esquivar": 60, "Derecho": 55, "Descubrir": 75,
              "Disfrazarse": 80, "Escuchar": 65, "Intimidar": 90, "Persuasión": 70, "Seguir rastros": 50, "Lengua propia (Francés)": 60,
              "Otras lenguas (Alemán)": 20, "Otras lenguas (Inglés)": 25},
         armas=[PISTOLA, MOSQUETE, ("Cuchillo de caza", "Combatir (Pelea)", 70, "1D4+2", 0, 1, 0, True, None)],
         texto="<b>Equipo:</b> pistolas de chispa (2), mosquetes (2), dagas (2), cuchillo de caza. <b>Armadura:</b> 1 punto (abrigo de cuero)."),
    dict(slug="policia-secreta", nombre="Agente de la policía secreta", tipo="npc", carpeta="París, 1794", lema="Agentes del Comité de Salvación Pública",
         generico=True, car=dict(str=65, con=60, siz=60, dex=55, app=45, int=60, pow=50, edu=55), pv=12, cor=35, bd="+1D4", corp=1, mov=8,
         hab={"Combatir (Pelea)": 50, "Armas de fuego (Arma corta)": 40, "Esquivar": 25, "Derecho": 30, "Descubrir": 50, "Disfrazarse": 35, "Escuchar": 45,
              "Intimidar": 50, "Seguir rastros": 40, "Lengua propia (Francés)": 55},
         armas=[PELEA, ("Porra", "Combatir (Pelea)", 50, "1D6", 0, 1, 0, True, None), PISTOLA],
         texto="<b>Equipo:</b> pistola de chispa, porra, pólvora, munición."),
    dict(slug="cazador", nombre="Cazador espectral", tipo="creature", carpeta="Criaturas", lema="Creación mágica de Rigault",
         car=dict(str=200, con=80, siz=190, dex=55, int=65, pow=90), pv=26, cor=0, bd="+1D6", corp=2, mov=8, armadura=1,
         hab={"Combatir (Pelea)": 40, "Esquivar": 27, "Sigilo": 70}, armas=[("Mordisco y pinza", "Combatir (Pelea)", 40, "3D6", 0, 1, 0, True, None)],
         san_perdida=("1", "1D6+2"),
         texto="Humanoide de carne gomosa y negra de dos metros, con ojos grandes y rojos, fauces de tiburón, abdomen distendido, pies de hombre y manos como "
               "pinzas de cangrejo. Es parcialmente inmaterial y parece flotar sobre el suelo.",
         notas="<b>Invisibilidad</b> a voluntad: un dado de penalización para golpearlo y uno de bonificación en su ataque. Solo armas encantadas o hechizos le "
               "dañan mientras es invisible. <b>Vinculación:</b> su vida está ligada a la estatuilla que Rigault enterró bajo la guillotina (no puede alejarse "
               "más de 1,6 km); si la figura se daña pierde 1D8 PV, y si se destruye, muere."),
    dict(slug="rigault-1794", nombre="Ciudadano Lucien Rigault (1794)", tipo="npc", carpeta="París, 1794", lema="52 años, físico hechizado",
         car=dict(str=100, con=90, siz=70, dex=80, app=70, int=90, pow=85, edu=80), pv=16, cor=0, bd="+1D6", corp=2, mov=9, edad=52, figura="rigault-1794",
         ocupacion="Físico; aspirante a Ser Supremo",
         hab={"Combatir (Pelea)": 60, "Armas de fuego (Arma corta)": 60, "Combatir (Espada)": 60, "Esquivar": 40, "Ciencia (Farmacología)": 55,
              "Ocultismo": 70, "Crédito": 55, "Escuchar": 60, "Medicina": 60, "Mitos de Cthulhu": 30, "Primeros auxilios": 80,
              "Lengua propia (Francés)": 80, "Otras lenguas (Latín)": 65, "Otras lenguas (Español)": 35},
         armas=[PELEA, ("Escalpelo", "Combatir (Pelea)", 60, "1D4", 0, 1, 0, True, None), PISTOLA, SABLE],
         texto="<b>Equipo:</b> instrumental médico, pistola de chispa (2), sable, escalpelo. PM 17 (más 9.946 en las calaveras encantadas, que solo puede "
               "usar en las catacumbas).",
         notas="Inmune al daño de armas de fuego, armas punzantes, caídas, quemaduras, etc.: por cada 6 puntos bloqueados se destruye una de las 9.946 "
               "calaveras de las catacumbas. Si el vínculo con Azathoth se rompe, recibe daño como cualquier ser humano. <b>Hechizos:</b> Consunción, "
               "Contactar con un servidor de los dioses exteriores, Convocar a un cazador espectral, Crear zombi, Encantar daga sacrificial, Llamar a "
               "Azathoth, Maldición de Azathoth, Puño de Yog-Sothoth, Ritual de sacrificio."),

    # ---------------- otros personajes (sin estadísticas en el libro) ----------------
    dict(slug="melodie", nombre="Melodie Benoit", tipo="npc", carpeta="Otros personajes", lema="Belleza de la corte, amada de Pressi",
         seccion=("h3", "Melodie Benoit")),
    dict(slug="benoit", nombre="Conde Benoit", tipo="npc", carpeta="Otros personajes", lema="Cortesano de Versalles, orgulloso monárquico",
         seccion=("h3", "Conde Benoit")),
    dict(slug="luis-xvi", nombre="Rey Luis XVI", tipo="npc", carpeta="Otros personajes", lema="El último rey de Francia", seccion=("h3", "Rey Luis XVI")),
    dict(slug="maria-antonieta", nombre="Reina María Antonieta", tipo="npc", carpeta="Otros personajes", lema="Uno de los símbolos más odiados de la aristocracia",
         seccion=("h3", "Reina María Antonieta")),
    dict(slug="hieronymus", nombre="Hieronymus Zann", tipo="npc", carpeta="Otros personajes", lema="Hijo de Dietrich y Céline, nacido en 1792",
         seccion=("h3", "Hieronymus Zann")),
    dict(slug="bossat", nombre="Madame Bossat", tipo="npc", carpeta="Otros personajes", lema="Casera de la imprenta de la calle de la Harpe",
         texto="Testigo del crimen de la imprenta: oyó llegar un carruaje blanco y vio a un aristócrata de capa oscura. No es capaz de describirlo."),
    dict(slug="robespierre", nombre="Maximilien Robespierre", tipo="npc", carpeta="Otros personajes", lema="El Incorruptible; dueño del Comité de Salvación Pública",
         texto="En junio de 1794 Robespierre es virtualmente un dictador. Visita la casa de Rigault, aunque sin probar bocado: su mera presencia muestra la "
               "influencia del doctor. El 8 de junio preside el Festival del Ser Supremo."),
    dict(slug="moreau", nombre="Gaston Moreau", tipo="npc", carpeta="Otros personajes", lema="Antiguo camarero de Fenalik, maître en la taberna de Alexis Roux",
         texto="Fue camarero del conde Fenalik y después sirvió a la familia Benoit. Mantiene su pasado en secreto: el tabernero Alexis Roux es un conocido "
               "informador de la policía. Se encontró con Zann en la calle Feydeau, cerca del teatro, pero ambos fingieron no conocerse."),
]

BASE = {"Antropología": 1, "Arqueología": 1, "Buscar libros": 20, "Cerrajería": 1, "Charlatanería": 5, "Contabilidad": 5, "Crédito": 0,
        "Derecho": 5, "Descubrir": 25, "Disfrazarse": 5, "Encanto": 15, "Equitación": 5, "Escuchar": 20, "Historia": 5, "Intimidar": 15,
        "Juego de manos": 10, "Lanzar": 20, "Mecánica": 10, "Medicina": 1, "Mitos de Cthulhu": 0, "Nadar": 20, "Naturaleza": 10, "Ocultismo": 5,
        "Orientarse": 10, "Persuasión": 10, "Primeros auxilios": 30, "Psicología": 10, "Saltar": 20, "Seguir rastros": 10, "Sigilo": 20,
        "Supervivencia": 10, "Tasación": 5, "Trepar": 20, "Conducir carruajes": 20, "Combatir (Pelea)": 25, "Armas de fuego (Arma corta)": 20,
        "Armas de fuego (Fusil)": 25}

S = "systems/CoC7/assets/icons/skills/"
TABLA_HAB = {
    "Antropología": ("anthropology", "anthropology"), "Arqueología": ("archaeology", "archaeology"), "Buscar libros": ("library-use", "library_use"),
    "Cerrajería": ("locksmith", "locksmith"), "Charlatanería": ("fast-talk", "fast_talk"), "Contabilidad": ("accounting", "accounting"),
    "Crédito": ("credit-rating", "credit_rating"), "Derecho": ("law", "law"), "Descubrir": ("spot-hidden", "spot_hidden"),
    "Disfrazarse": ("disguise", "disguise"), "Encanto": ("charm", "charm"), "Equitación": ("ride", "ride"), "Escuchar": ("listen", "listen"),
    "Esquivar": ("dodge", "dodge"), "Historia": ("history", "history"), "Intimidar": ("intimidate", "intimidate"),
    "Juego de manos": ("sleight-of-hand", "sleight_of_hand"), "Lanzar": ("throw", "fighting_throw"), "Mecánica": ("mechanical-repair", "mechanical_repair"),
    "Medicina": ("medicine", "medicine"), "Mitos de Cthulhu": ("cthulhu-mythos", "cthulhu_mythos"), "Nadar": ("swim", "swim"),
    "Naturaleza": ("natural-world", "natural_world"), "Ocultismo": ("occult", "occult"), "Orientarse": ("navigate", "navigate"),
    "Persuasión": ("persuade", "persuade"), "Primeros auxilios": ("first-aid", "first_aid"), "Psicología": ("psychology", "psychology"),
    "Saltar": ("jump", "jump"), "Seguir rastros": ("track", "track"), "Sigilo": ("stealth", "stealth"), "Tasación": ("appraise", "appraise"),
    "Trepar": ("climb", "climb"), "Supervivencia": ("survival-any", "survival_any"), "Conducir carruajes": ("drive-carriage", "drive_auto"),
    "Combatir (Pelea)": ("fighting-brawl", "fighting_brawl"), "Armas de fuego (Arma corta)": ("firearms-handgun", "firearms_handgun"),
    "Armas de fuego (Fusil)": ("firearms-rifle-shotgun", "firearms_rifle_shotgun"), "Ciencia (Farmacología)": ("science-pharmacy", "science_pharmacy"),
    "Combatir (Espada)": ("fighting-sword", "fighting_sword"), "Combatir (Lanza)": ("fighting-spear", "fighting_spear"),
    "Combatir (Hacha)": ("fighting-axe", "fighting_axe"), "Combatir (Látigo)": ("fighting-whip", "fighting_whip"), "Trato con animales": ("animal-handling", "animal_handling"),
    "Armas de fuego (Artillería)": ("firearms-artillery", "firearms_artillery"),
}
ESPECIALIDAD = {"Combatir": "Combatir", "Armas de fuego": "Armas de fuego", "Ciencia": "Ciencia", "Otras lenguas": "Otras lenguas",
                "Lengua propia": "Lengua propia", "Arte/Artesanía": "Arte/Artesanía"}


def hab_info(nombre):
    """-> (CoC ID o None, icono, especialidad o None, nombre de la habilidad)."""
    esp, sub = None, nombre
    if "(" in nombre:
        base, s = nombre.split("(", 1)
        if base.strip() in ESPECIALIDAD: esp, sub = ESPECIALIDAD[base.strip()], s.rstrip(")").strip()
    if nombre in TABLA_HAB:
        cid, ico = TABLA_HAB[nombre]
        return f"i.skill.{cid}", S + ico + ".svg", esp, sub
    if esp == "Otras lenguas": return "i.skill.language-any", S + "language.svg", esp, sub
    if esp == "Lengua propia": return "i.skill.language-own", S + "language.svg", esp, sub
    if esp == "Arte/Artesanía": return None, S + "art_craft.svg", esp, sub
    return None, S + "jump.svg", esp, sub


TOMOS = [
    dict(slug="vacio-supremo", nombre="El vacío supremo", idioma="Latín", cordura="2D6", mitos=(3, 6), porcentaje=27,
         estudio=(30, "CoC7.weeks"), img="icons/sundries/books/book-black-grey.webp",
         desc="<p><i>En latín, autor desconocido, 1520.</i> Manuscrito iluminado encuadernado en cuero negro con bisagras de latón, perseguido por el Tribunal "
              "del Santo Oficio de Sevilla; solo una copia sobrevivió a la quema. Describe los sacrificios humanos que los aztecas realizaban en honor a "
              "«Azotottal» (Azathoth) y los compara con los métodos de la Inquisición. Fenalik lo obtuvo en 1588 de manos de la Inquisición española.</p>"
              "<p>Mirar sus ilustraciones cuesta 1 punto de Cordura automáticamente. Quien sepa latín descifra los pasajes relevantes en 12 horas "
              "(ayuda de juego 5): si una persona que ha escuchado la Música del Más Allá es guillotinada por una hoja con el sello de Rigault, la "
              "invocación de Azathoth queda anulada.</p><p><b>Hechizos sugeridos:</b> Conversar con Aquellos que Moran en el Exterior, Convocar a un "
              "guardián invisible, Atadura negra, Inscribir mandala sacrificial, Manifestación de la Estrella Negra, Fuego oscuro de Azotottal, Ritual de "
              "sacrificio.</p>"),
]
OBJETOS = [
    ("polvos-rigault", "Mezcla de polvos de Rigault", "icons/consumables/potions/bottle-round-corked-pink.webp",
     "<p>Preparado del doctor Rigault contra el conde. Si se le lanza, Fenalik queda debilitado durante 2D6 asaltos y sufre un dado de penalización en todos "
     "sus ataques. No permite hacerle daño.</p>"),
    ("panuelo-ma", "Pañuelo bordado «M. A.»", "icons/equipment/neck/collar-rounded-cloth-white.webp",
     "<p>Pañuelo de encaje manchado de sangre y bordado con las iniciales M. A., encontrado junto a las huellas del carruaje blanco frente a la imprenta.</p>"),
    ("libro-cuentas", "Libro de cuentas de Rigault", "icons/sundries/books/book-worn-brown.webp",
     "<p>Entradas por fechas con dos o tres letras asociadas a un topónimo (París, Lyon, Nantes) y un total al final del día: un listado de las víctimas de "
     "las guillotinas con el sello ritual. El total asciende a 9.946.</p>"),
    ("estatuilla-cazador", "Estatuilla del cazador espectral", "icons/commodities/treasure/figurine-idol.webp",
     "<p>Figura empleada para crear al cazador espectral, enterrada bajo la guillotina. Si recibe daño, el cazador pierde 1D8 PV; si se destruye, muere.</p>"),
    ("violin-zann", "Violín de Dietrich Zann", "icons/tools/instruments/lute-gold-brown.webp",
     "<p>El instrumento con el que Zann puede interpretar la Música del Más Allá, la pieza que hace enloquecer a cuantos la escuchan.</p>"),
    ("simulacro", "El Simulacro de Sedefkar", "icons/commodities/treasure/bust-carved-stone.webp",
     "<p>La estatua que protege a Fenalik de los rayos del sol: sus piezas se transforman en prendas de ropa al tocar su piel. Lo que dañe el Simulacro daña "
     "al conde; si queda hecho añicos, Fenalik se derrumba gritando de dolor y sumido en la locura.</p>"),
]
ITEM_ICONO = {
    "Uniforme del ejército real": "icons/equipment/chest/coat-collared-blue.webp", "Uniforme de zapador": "icons/equipment/chest/coat-collared-blue.webp",
    "Pólvora y munición": "icons/weapons/ammunition/shot-round-blue.webp", "Bota de vino": "icons/consumables/drinks/wine-amphora-clay-gray.webp",
    "Mano de madera": "icons/equipment/hand/glove-leather-brown.webp", "Bolsa con provisiones y herramientas": "icons/containers/bags/sack-cloth-tan.webp",
}
