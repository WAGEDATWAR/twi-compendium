"""Task 3.7b: split homonym files and re-home identity-question claims (D-028). Run once from a clean tree.

Moves claims verbatim (or with the subject named) between files, deletes emptied files, renames two files, adds a
Thornst (Halfseeker) file. Afterwards run `check_cites_kept.py` (no cited line lost) and `lint_entities.py`.

  python -I src/tools/apply_3_7b.py
"""
import os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
E = os.path.join(ROOT, "Entities")


def rd(p):
    return open(os.path.join(E, p), encoding="utf-8-sig").read()


def wr(p, s):
    open(os.path.join(E, p), "w", encoding="utf-8", newline="\n").write(s)


def section(text, heading):
    """-> list of claim lines under '## heading' (up to the next '## ')."""
    out = []; on = False
    for line in text.splitlines():
        if line.startswith("## "):
            on = line[3:].strip() == heading; continue
        if on and line.startswith("- "):
            out.append(line)
    return out


def insert_before(text, heading, block):
    marker = f"\n## {heading}\n"
    assert marker in text, heading
    return text.replace(marker, "\n" + block.rstrip("\n") + marker, 1)


def append_to_section(text, heading, lines):
    """Append claim lines at the end of '## heading'."""
    rows = text.split("\n"); i = rows.index(f"## {heading}"); j = i + 1
    while j < len(rows) and not rows[j].startswith("## "):
        j += 1
    while rows[j - 1] == "":
        j -= 1
    rows[j:j] = lines
    return "\n".join(rows)


def git(*a):
    subprocess.run(["git", *a], cwd=ROOT, check=True)


# 1. Council.md -> Wistram.md and Council_of_Liscor.md
council = rd("Organisations/Council.md")
wis = section(council, "Wistram's Council"); lis = section(council, "Liscor's Council")
assert len(wis) == 4 and len(lis) == 4
w = rd("Places/Wistram.md").rstrip("\n") + "\n## The Council\n" + "\n".join(wis) + "\n"
wr("Places/Wistram.md", w)
col = rd("Organisations/Council_of_Liscor.md")
col = append_to_section(col, "The election", [lis[0]])
col = append_to_section(col, "Decisions", lis[1:])
wr("Organisations/Council_of_Liscor.md", col)
git("rm", "-q", "Entities/Organisations/Council.md")

# 2-3. Americans.md keeps the Rhir group and absorbs America_Group.md; Gravetender's Fist claims move out
am = rd("Organisations/Americans.md"); ag = rd("Organisations/America_Group.md")
rhir = section(am, "The summoned group in Rhir"); gf = section(am, "Americans in Gravetender's Fist")
call = section(ag, "Overview")
assert len(rhir) == 9 and len(gf) == 5 and len(call) == 4
gf[0] = gf[0].replace("- Most of the people", "- Most of the people", 1)
am_new = (
    "# Americans\n"
    "> Type: group | Also called: summoned group; the Americans; America Group | First appears: Book 2, ChInterlude_The_Call\n"
    "> See also: Chat, BlackMage, Tom, Rhir, Blighted Kingdom. The Americans in Gravetender's Fist (Baleros) are a different group: see Gravetender's Fist\n"
    "## The summoned group in Rhir\n" + "\n".join(rhir) + "\n"
    "## The America Group call\n" + "\n".join(call) + "\n"
    "- {reveal} The America Group speaker matches Richard, the summoned group's leader: both are a Level 26 [Knight] in a group whose [Hero] class has never levelled, and Richard later waits for another call from [BlackMage]. (Book 2, ChInterlude_The_Call L63,L72; Book 2, Ch1.00C L19,L201; Book 6, Ch1.03C L131)\n"
)
wr("Organisations/Americans.md", am_new)
git("rm", "-q", "Entities/Organisations/America_Group.md")
g = rd("Organisations/Gravetender_s_Fist.md")
g = insert_before(g, "Book 10", "## The Americans in the company\n" + "\n".join(gf) + "\n")
g = g.replace("> See also: Quallet Marshhand, United Nations company, Ken", "> See also: Quallet Marshhand, United Nations company, Ken, Johanas. Not the Americans summoned to Rhir (see Americans)")
wr("Organisations/Gravetender_s_Fist.md", g)

# 5. Golden Triangle is a scheme, not a place
git("mv", "Entities/Places/Golden_Triangle.md", "Entities/Concepts/Golden_Triangle.md")
gt = rd("Concepts/Golden_Triangle.md").replace("> Type: place | Also called: |", "> Type: concept | Also called: the scheme; pyramid scheme |")
wr("Concepts/Golden_Triangle.md", gt)

# 6. Goblin_army.md -> Reiss_s_army.md
ga = section(rd("Organisations/Goblin_army.md"), "Overview")
assert len(ga) == 6 and "Ch2.29" in ga[0] and "Ch3.05L" in ga[2] and "Ch3.18T" in ga[3] and "Ch3.30" in ga[4] and "Ch5.48G" in ga[5]
b2 = [
    "- {event} Hundreds, or thousands, of the Goblin Lord's Goblins streamed across the plains against fleeing Gnolls and the few Gnolls holding them off, with a main host like a black tide and Hobs firing arrows among it. (Book 2, Ch2.29 L349-351,L374)",
    "- Ryoka saw over a hundred Hobs advancing among the Goblin Lord's host. (Book 2, Ch2.29 L374-376)",
]
b3 = [
    "- {event} The Goblin host marched past Liscor's walls in one mass, loosing arrows at the [Guardsmen] on the battlements, and a glowing ward deterrent on the wall kept it from retaliating as it went north. (Book 3, Ch3.05L L23-25)",
    "- Olesm tells Lyonette of the same Goblin army's sacking of Esthelm. (Book 3, Ch3.05L L190)",
    "- {event} Hundreds of enemy Goblins gathered around campfires outside the ruined city where the Redfang Goblins hid, boxing them in; the Redfangs wondered whether the destruction had all been the Goblin Lord's forces. (Book 3, Ch3.18T L41,L57-58)",
]
b4 = ["- The Goblin Lord's army was thousands strong, with black-armoured warriors marching alongside undead, and it ran into a snowstorm in winter without finding easy prey. (Book 4, Ch3.30 L457-458)"]
b9 = ["- {event} Over a hundred thousand Goblins, in black armour and without, with thousands of Hobs, wagons, pack animals, mounted Goblins and large Shield Spiders, ran south; Lord Pellmia judges them to be the Goblins from Dwarfhalls Rest, driven south by Tyrion Veltras's plan. (Book 9, Ch5.48G L280,L298,L301,L320)"]
ra = rd("Organisations/Reiss_s_army.md")
ra = insert_before(ra, "Book 3: Esthelm", "## Book 2: the battle with Zel Shivertail\n" + "\n".join(b2) + "\n")
ra = ra.replace("\n## Book 3: Esthelm\n", "\n## Book 3: Liscor and Esthelm\n" + "\n".join(b3) + "\n", 1)
ra = insert_before(ra, "Book 6: the march north", "## Book 4: the winter march\n" + "\n".join(b4) + "\n")
ra = append_to_section(ra, "Book 9: the Goblin war", b9)
ra = ra.replace("Reiss's lieutenants, Tremborag, Dwarfhalls Rest, Redfang Tribe, Flooded Waters tribe, Goblin army", "Reiss's lieutenants, Tremborag, Dwarfhalls Rest, Redfang Tribe, Flooded Waters tribe")
ra = ra.replace("First appears: Book 3, Ch3.20T", "First appears: Book 2, Ch2.29")
wr("Organisations/Reiss_s_army.md", ra)
git("rm", "-q", "Entities/Organisations/Goblin_army.md")

# 7. Princess.md: Book 2 claims -> Lyonette.md; Book 1 thief -> Web-ring_thief.md
pr = section(rd("Characters/Princess.md"), "Overview")
assert len(pr) == 7 and "Ch1.40" in pr[0] and "Ch1.40" in pr[1]
ly_new = [
    "## Stealing in Liscor (Book 2)",
    "- {reveal} The Human girl Krshia trapped as a thief, whose ring destroyed Krshia's shop, is Lyonette du Marquin. (Book 2, Ch2.19 L251; Book 2, Ch2.34 L240)",
    "- Before Erin takes her in, Lyonette is a starving [Princess] stealing from Liscor's market stalls in the winter chill, using her last few charges of [Invisibility] and spells to open locks. (Book 2, Ch2.18 L482-484)",
    "- Lyonette believes richness is her birthright and that she deserves everything she takes. (Book 2, Ch2.18 L484)",
    "- Krshia catches her, noting that invisibility is not enough against the Gnolls' sense of smell. (Book 2, Ch2.18 L487-491)",
    "- Lyonette's invisibility breaks, and in fear she fires a ring and screams \"Ignis!\", whose fireball destroys a stall and engulfs the Gnoll. (Book 2, Ch2.18 L493-500)",
    "- Gnolls seize Lyonette from behind, capturing her hand and ring. (Book 2, Ch2.18 L502-503)",
]
ly = rd("Characters/Lyonette.md")
ly = insert_before(ly, "What she did to Krshia", "\n".join(ly_new) + "\n")
ly = ly.replace("First appears: Book 2, Ch2.21", "First appears: Book 2, Ch2.18")
wr("Characters/Lyonette.md", ly)
git("mv", "Entities/Characters/Princess.md", "Entities/Characters/Web-ring_thief.md")
wt = (
    "# Web-ring thief\n"
    "> Type: person | Also called: the filthy girl | First appears: Book 1, Ch1.40\n"
    "> See also: Ceria Springwalker, Gerial, Sostrom, Gazi. Whether she is Lyonette is an open question (I04 in src/ledgers/open_questions_conflicts.md)\n"
    "## Overview\n"
    "- In Liscor's street a filthy blonde girl with pale skin, hiding behind a shopkeeper's stall, rushes out when her [Invisibility] spell fails, and fires a web-shooting emerald ring that pins Gerial and Sostrom and cocoons Ceria. (Book 1, Ch1.40 L277-281)\n"
    "- Gazi severs the web with her sword, and the girl has already fled down an alleyway. (Book 1, Ch1.40 L282-284)\n"
)
wr("Characters/Web-ring_thief.md", wt)

# 8. Thornst the Halfseeker
th = (
    "# Thornst (Halfseeker)\n"
    "> Type: person | Also called: Thornst | First appears: Book 9, Ch5.57\n"
    "> See also: Halfseekers, Garen Redfang, Keilam, Halassia Evergleam, Ukrina. Not Ser Thornst, the [Spring Knight]\n"
    "## Overview\n"
    "- Thornst is a half-Elf from Terandria and the newest member of the earlier Halfseekers. (Book 9, Ch5.57 L284)\n"
    "- Thornst is the oldest of the group except for Jelaqua, but at times acts the youngest, younger even than Garen. (Book 9, Ch5.58 L403)\n"
    "- {state} In Garen's memory of the room where the Halfseekers divided their loot and he killed four of them, Thornst lies dead with his bow in hand, killed before he could attack. (Book 9, Ch5.57 L620-625)\n"
    "- The Halfseekers' share of the fortune paid for the funerals and for money to the families of Thornst, Keilam and Halassia. (Book 9, Ch5.58 L386)\n"
    "- {belief} Jelaqua says Thornst was new and would have kept quiet. (Book 9, Ch5.59 L644-645)\n"
)
wr("Characters/Thornst_Halfseeker.md", th)
git("add", "-A", "Entities")
print("applied")
