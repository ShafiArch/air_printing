"""All text for the Air Printing page and spreads, in one place.
Writing rule: no em dashes, en dashes or double hyphens."""

TITLE = "Air Printing"
SUB = "Printing the blank space"
KICKER = "Speculative fabrication research · 2026"
AUTHOR = "Shafiul Islam"
AUTHOR_LONG = "Shafiul Islam, MS Design Technology, University of Washington"

LEDE = ("Matter is mostly empty space. Air Printing turns that observation into a way of making: "
        "instead of laying material along a path, six robotic injectors print the void. They push "
        "metered pulses of air into a soft medium (mud, clay, molten plastic or fresh concrete) until "
        "only thin walls are left between the bubbles. When the medium sets, the walls hold, and the "
        "blank space becomes a structure.")

SECTIONS = [
    ("premise", "01", "Premise", "Matter is mostly blank space"),
    ("inversion", "02", "Inversion", "Print the void"),
    ("machine", "03", "Machine", "Six arms, one medium"),
    ("process", "04", "Process", "Fill, plunge, inject, pack, set, release"),
    ("material", "05", "Material", "Soft now, solid later"),
    ("lattice", "06", "Lattice", "Geometry from pressure"),
    ("architecture", "07", "Architecture", "From block to building"),
    ("lineage", "08", "Lineage", "Shaping with air"),
]

PREMISE = {
    "h2": "Matter is mostly blank space",
    "sub": "From the atom to the foam",
    "blocks": [
        ("The atom", "An atom is almost all void. Its nucleus holds nearly all of its mass, yet it is tens of "
         "thousands of times smaller across than the atom itself; if an atom were a stadium, the nucleus "
         "would be a pea at the center. Quantum physics fills that space with fields and probability, but "
         "as far as mass goes, it is a blank page."),
        ("Molecule and crystal", "Molecules repeat the pattern. The four bonds of a carbon atom in methane or "
         "diamond point to the corners of a tetrahedron, 109.47 degrees apart, with open space between them; "
         "crystals pack atoms into lattices that leave gaps."),
        ("Living matter", "Nature builds with voids as well. Trabecular bone is a lattice of thin struts, more "
         "than half of it empty; balsa and cork are mostly air held in cell walls; pumice floats."),
    ],
    "question": ("So why do we print with material? Every 3D printer pays for each gram it lays down. "
                 "Air Printing asks the opposite: print the blank space, and let the material be only "
                 "what is left in between."),
    "scale": [
        ("Atom", "nucleus tens of thousands of times smaller than the atom"),
        ("Molecule", "109.47 degrees between the bonds of carbon"),
        ("Crystal", "atoms in a lattice, gaps between"),
        ("Foam", "four edges meet at 109.47 degrees"),
        ("Bone", "more than half void"),
        ("Air printed lattice", "70 to 90 percent air"),
    ],
}

INVERSION = {
    "h2": "Print the void",
    "sub": "Figure and ground, reversed",
    "blocks": [
        ("Drawing with matter", "A conventional printer draws with matter. An extruder lays a bead of plastic "
         "or concrete along a path, layer by layer, and the part costs what it weighs. Sparse infill saves "
         "material, but every strut of it still has to be drawn, one bead at a time."),
        ("Drawing with air", "Air Printing reverses figure and ground. The build volume starts full, a vat of "
         "soft medium, and the printer draws with air. Each injection opens a cell; the cells grow, press "
         "against one another and squeeze the medium into thin walls and struts. The lattice is what the "
         "air leaves behind."),
        ("The cheapest material", "Air is free, it is everywhere, and it needs no supply chain. A part that "
         "is 80 percent air needs a fifth of the material of a solid part of the same size."),
    ],
}

MACHINE = {
    "h2": "Six arms, one medium",
    "sub": "Six air injectors around one table",
    "blocks": [
        ("The table", "Six robotic arms stand around a rectangular print table, each on its own riser, placed "
         "where the part needs them rather than on a grid. Four work from the back and the sides; two hold "
         "the front corners, so the front of the part stays open to view. Each arm carries a pneumatic "
         "injector modeled on a medical syringe: a barrel that meters a set volume of air, a plunger driven "
         "by a servo, a one way valve that keeps the medium out, and a fine needle that can be heated for "
         "molten plastic."),
        ("Working together", "The arms work at a moving front. A band of fresh medium rides at the top of the "
         "part; the needles foam it pulse by pulse, and below the band the thin walls drain and set, leaving "
         "struts. Arms on opposite sides of the part fire together, so the push on the soft medium stays "
         "even and the lattice does not drift. Between them the six reach every point of the part, and "
         "working in parallel they open up to six cells at once."),
    ],
    "facts": [
        ("Arms", "Six, six axis, on risers around the table"),
        ("Table", "2.6 by 1.8 m"),
        ("Part", "Free form lattice shell, about 1.25 m tall"),
        ("Injector", "Syringe barrel, servo plunger, check valve, heated needle"),
        ("Sensing", "Ultrasound, to watch cells grow inside opaque media"),
        ("Control", "Void map in Rhino and Grasshopper; one score for six arms"),
    ],
    "anatomy": [
        ("1", "Servo", "drives the plunger"),
        ("2", "Barrel", "holds one charge of air"),
        ("3", "Plunger", "meters it out, a pulse at a time"),
        ("4", "Pressure sensor", "reads the cell as it grows"),
        ("5", "Check valve", "keeps the medium out"),
        ("6", "Heater sleeve", "for molten plastic"),
        ("7", "Needle", "0.8 to 3 mm"),
    ],
}

PROCESS = {
    "h2": "Fill, plunge, inject, pack, set, release",
    "sub": "Six steps from slurry to structure",
    "steps": [
        ("Fill", "The mold is filled with a medium that is soft now and solid later."),
        ("Plunge", "Each arm drives its needle to the next point of the void map."),
        ("Inject", "A metered pulse of air opens a cell; the pulse volume sets its size."),
        ("Pack", "Cells grow until they meet, and the medium between them thins into walls."),
        ("Set", "The medium dries, cures or cools and locks the cells in place."),
        ("Release", "The mold opens, excess medium drains back for reuse, and the lattice stands."),
    ],
    "gif": "Six injectors raise a free form lattice from the bottom up; fresh cells show orange, and the wet walls drain into struts.",
}

MATERIAL = {
    "h2": "Soft now, solid later",
    "sub": "Mud, clay, molten plastic, concrete",
    "body": ("Any medium that holds a bubble while it is soft and keeps it once it sets can be air printed. "
             "The working window sets the pace of the print: hours for mud and clay, one to three hours for "
             "concrete, and minutes for plastic, which has to be kept hot."),
    "cols": ("Medium", "Working window", "Sets by", "Needle", "Afterlife"),
    "rows": [
        ("Mud, earth and fiber", "Hours", "Drying", "Cold", "Returns to the soil"),
        ("Clay slip", "Hours", "Drying, then firing", "Cold", "Reclaimed until fired"),
        ("Molten plastic, recycled PP or PET", "Minutes", "Cooling", "Heated", "Remelted"),
        ("Concrete or geopolymer", "1 to 3 hours", "Hydration", "Cold, flushed after use", "Crushed into aggregate"),
    ],
    "samples": ["Mud", "Clay", "Recycled plastic", "Concrete"],
}

LATTICE = {
    "h2": "Geometry from pressure",
    "sub": "The void map and the laws of foam",
    "blocks": [
        ("The void map", "The design is drawn as its negative. In Rhino and Grasshopper, a boundary is filled "
         "with void seeds; a relaxation step spaces them evenly; a field grades their size, small and dense "
         "where the lattice carries load, large and open where it only encloses. Each seed becomes an "
         "injection: a position, a volume and a moment in the sequence."),
        ("Plateau's laws", "Pressure forms the walls, so they find their own minimal surfaces. Three walls meet "
         "at 120 degrees along an edge, and four edges meet at 109.47 degrees at a node, the same angle as "
         "the bonds of a carbon atom. The lattice inherits the geometry of matter."),
        ("Closed and open", "Closed cells trap still air, which insulates and floats. A larger pulse bursts the "
         "wall between two cells and opens the lattice to light, air and sound."),
    ],
    "code_title": "One score for six arms, as pseudo code",
    "code": [
        ("cm", "// void map to six arms"),
        ("", "<b>voids</b>   = relax(seed(boundary, n))"),
        ("", "<b>size</b>(v) = lerp(r_min, r_max, field(v))"),
        ("", "<b>sector</b>  = 6 sectors of 60 degrees, one per arm"),
        ("", "<b>order</b>   = bottom to top, core to skin"),
        ("", ""),
        ("", "<b>for each</b> step"),
        ("", "   take the next void in every sector"),
        ("", "   opposite arms fire together"),
        ("", "   plunge along the approach vector"),
        ("", "   pulse air, volume from size(v)"),
        ("", "   withdraw while the next pair fires"),
        ("", ""),
        ("", "<b>wait</b> for the medium to set; drain; release"),
    ],
}

ARCHITECTURE = {
    "h2": "From block to building",
    "sub": "The Void Pavilion and other uses",
    "blocks": [
        ("Uses", "Air printed parts are light, they insulate, and they are cheap to make: earth blocks that are "
         "mostly air, acoustic panels with open cells, screens that grade from solid to open for light and "
         "view, floats for flood prone sites, and shells whose thickness is mostly void."),
        ("The Void Pavilion", "The first test at building scale is a vault of air printed earth blocks, each "
         "printed in one session on the six arm table. Cells are small and dense at the springing, where the "
         "thrust gathers, and open up toward the crown, where the vault lets the light through."),
    ],
    "numbers": [
        ("2,400 kg", "one cubic meter of solid concrete"),
        ("480 kg", "the same cube, air printed at 80 percent void"),
        ("50 times", "still air conducts heat at least fifty times more slowly than concrete"),
    ],
}

LINEAGE = {
    "h2": "Shaping with air",
    "sub": "Lineage and next steps",
    "items": [
        ("Glassblowing", "A breath through a blowpipe has shaped molten glass for about two thousand years."),
        ("Aerated concrete, 1920s", "Concrete foamed with gas into blocks that are mostly air."),
        ("Binishells, 1960s", "Dante Bini laid concrete on a membrane and lifted it into a dome with air."),
        ("Soap films and foams", "Frei Otto found minimal forms in soap films; the Weaire Phelan foam shaped the Beijing Water Cube in 2008."),
    ],
    "next": [
        ("Bench", "One syringe in a clear gel that stands in for clay, to film how pulse volume and pressure set the size of a cell."),
        ("Pair", "Two opposite arms in clay slip, to test the pressure balance and the wall thickness."),
        ("Table", "Six arms and earth blocks, with compression and thermal tests; then the vault."),
    ],
}

FACTS = [
    ("Type", "Speculative fabrication research"),
    ("Year", "2026"),
    ("Author", AUTHOR_LONG),
    ("Tools", "Rhino, Grasshopper (void map and toolpath)"),
    ("Images", "Renders, animation and diagrams generated with AI"),
]
