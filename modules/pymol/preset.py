#A* -------------------------------------------------------------------
#B* This file contains source code for the PyMOL computer program
#C* Copyright (c) Schrodinger, LLC.
#D* -------------------------------------------------------------------
#E* It is unlawful to modify or remove this copyright notice.
#F* -------------------------------------------------------------------
#G* Please see the accompanying LICENSE file for further information.
#H* -------------------------------------------------------------------
#I* Additional authors of this source file include:
#-*
#-*
#-*
#Z* -------------------------------------------------------------------

cmd = __import__("sys").modules["pymol.cmd"]
from . import util
import traceback

polar_contacts_suffix = "_pol_conts"
default_polar_contacts = "polar_contacts"

tmp_sele = "_p_tmp"

prot_and_dna_sele = "(resn ALA+CYS+CYX+ASP+GLU+PHE+GLY+HIS+HID+HIE+HIP+HISE+HISD+HISP+ILE+LYS+LEU+MET+MSE+ASN+PRO+GLN+ARG+SER+THR+VAL+TRP+TYR+A+C+T+G+U+DA+DC+DT+DG+DU+DI)"
wat_sele = "solvent"
ion_sele = "(resn CA,HG,K,NA,ZN,MG,CL)"
solv_sele = "("+wat_sele+"|"+ion_sele+")"
lig_excl = "(resn MSE)"
lig_sele = "((hetatm or not "+prot_and_dna_sele+") and not ("+solv_sele+"|"+ion_sele+"|"+lig_excl+"))"
lig_and_solv_sele = "("+lig_sele+"|"+solv_sele+")"
# what a preset may color by element: a nucleic acid cartoon takes its
# colors from P and the base nitrogens, so those keep theirs
by_element = "(not elem C and not polymer.nucleic)"

# "illustration" switched the look "flat" on: the next preset switches it off
_lit_by_preset = False

def get_sname_oname_dname(selection, _self=cmd):
    '''
    Get a named selection, object names and a distance (polar contacts) name
    '''
    _self.select(tmp_sele, selection)

    if selection not in _self.get_object_list():
        selection = ' '.join(_self.get_object_list(tmp_sele))

    if selection and ' ' not in selection:
        dname = selection + polar_contacts_suffix
    else:
        dname = default_polar_contacts

    return tmp_sele, selection, dname

def _prepare(selection,polar_contacts=None,_self=cmd):
    cmd=_self
    # this function should undo everything that is done by any preset function in this module
    # (except for coloring)

    s, selection, dname = get_sname_oname_dname(selection, _self=cmd)

    if _lit_by_preset:
        look('default', _self=cmd)
    cmd.cartoon("auto",s)
    cmd.hide("everything",s)

    cmd.set("two_sided_lighting",0) # global
    cmd.unset("cartoon_debug") # global
    cmd.unset("ray_transparency_oblique") # global
    cmd.unset("ray_transparency_oblique_power") # global
    cmd.unset("ambient_occlusion_mode", selection)
    cmd.unset("cartoon_cylindrical_helices", selection)
    cmd.unset("transparency",s)
    cmd.unset("cartoon_transparency",s)
    # the rows of the Transparency menu: what they set on the objects
    for name in TRANSPARENCY.values():
        cmd.unset(name,selection)
    cmd.unset("surface_color", selection)
    cmd.unset("surface_color", s) # per atom: interaction
    cmd.unset("surface_quality", selection)
    cmd.unset("surface_type",selection)
    cmd.unset("solvent_radius",selection)
    # Not sphere_scale, stick_radius or stick_color: since 4.49 no preset
    # sets them (ligands are "ball_and_stick"), so they are the user's.
    cmd.unset("cartoon_highlight_color",selection)
    cmd.unset("cartoon_fancy_helices",selection)
    cmd.unset("cartoon_smooth_loops",selection)
    cmd.unset("cartoon_flat_sheets",selection)
    cmd.unset("cartoon_side_chain_helper",selection)
    cmd.unset("cartoon_tube_radius",selection)
    if polar_contacts is None:
        polar_contacts = dname
        if polar_contacts in cmd.get_names('objects'):
            cmd.delete(polar_contacts)

    return s, selection, dname

def simple(selection="(all)",_self=cmd):
    cmd=_self
    s, selection = _prepare(selection, _self=cmd)[:2]
    util.cbc(s,_self=cmd)
    cmd.show("ribbon",s)
    cmd.show("lines","(byres (("+s+" & r. CYS+CYX & n. SG) & bound_to ("+s+" & r. CYS+CYX & n. SG))) & n. CA+CB+SG")
    # try to show what covalent ligands are connected to...
    cmd.show("sticks","("+lig_sele+" and ("+s+")) extend 2")
    cmd.show("sticks","byres (("+lig_sele+" and ("+s+") and not resn ACE+NAC+NME+NH2) extend 1)")
    cmd.hide("sticks","("+s+") and ((not rep sticks) extend 1)")
    cmd.show("sticks","("+lig_sele+" and ("+s+")) extend 2")
    # color by atom if lines or sticks are shown
    util.cnc("(( rep lines or rep sticks or ("+lig_and_solv_sele+")) and ("+s+"))",_self=cmd)
    cmd.show("nonbonded","("+lig_and_solv_sele+" and ("+s+"))")
    cmd.show("lines","("+lig_and_solv_sele+" and ("+s+"))")
    cmd.delete(s)

def _ball_and_stick_ligand(lig, _self=cmd):
    # How every preset draws a ligand: the representation of its own, at
    # its own sizes and in the colors of the atoms. No sphere, stick or
    # color setting is written (until 4.48: sticks plus small spheres).
    _self.show("ball_and_stick", lig)


def _show_hetero(s, _self=cmd):
    # ligands as balls and sticks; ions and the like as they were
    _ball_and_stick_ligand('organic & ?' + s, _self)
    _self.show('licorice', 'inorganic & ?' + s)

def simple_no_solv(selection="(all)",_self=cmd):
    cmd=_self
    simple(selection,_self=_self)
    s, selection = get_sname_oname_dname(selection, _self=_self)[:2]
    cmd.hide("everything","("+solv_sele+" and "+s+")")
    cmd.delete(s)

def ligands(selection="(all)",_self=cmd):
    cmd=_self
    try:
        s, selection, polar_contacts = _prepare(selection, _self=cmd)
        host = "_preset_host"
        solvent = "_preset_solvent"
        near_solvent = "_preset_solvent"
        lig = "_preset_lig"
        cmd.select(host,s+" and "+prot_and_dna_sele)
        cmd.select(solvent,s+" and "+solv_sele)
        cmd.select(lig,s+" and "+lig_sele)
        cmd.select(near_solvent,s+" and ("+solvent+" within 4 of "+lig+")")

        util.cbac("(("+s+") and "+by_element+")",_self=cmd)
        cmd.hide("everything",s)
        cmd.show("cartoon",host)
        cmd.show("lines","("+s+" and byres ("+host+" within 5 of "+lig+"))")
        _ball_and_stick_ligand(lig, _self=cmd)
        cmd.show("sticks",solvent+" and neighbor "+lig)
        cmd.show("lines","("+s+" and (rep lines extend 1) and "+lig+")")

        if cmd.count_atoms(lig):
            cmd.dist(polar_contacts,host+"|"+near_solvent,lig+"|"+near_solvent,
                     mode=2,quiet=1,label=0,reset=1) # hbonds
            if polar_contacts in cmd.get_names():
                cmd.enable(polar_contacts)
                cmd.hide("labels",polar_contacts)
                cmd.show("dashes",polar_contacts)
        else:
            cmd.delete(polar_contacts)
        cmd.show("nonbonded",lig+"|"+host+"|"+near_solvent)
        if cmd.count_atoms(lig):
            cmd.zoom(lig,3, animate=1)
        cmd.delete(host)
        cmd.delete(solvent)
        cmd.delete(near_solvent)
        cmd.delete(lig)
    except:
        traceback.print_exc()
    cmd.delete(s)

def ball_and_stick(selection="(all)",mode=1,_self=cmd):
    '''
    Everything in `selection` as "ball_and_stick", the representation.

    mode = 1: balls and bonds in the colors of the atoms (until 4.48:
    sticks of 0.14 in white plus spheres at scale 0.25)

    mode = 2: balls and bonds colored by element, whatever color the
    atoms have: ball_and_stick_color is set to "atomic" on the atoms
    (until 4.48: stick_ball with white sticks, set for everything)

    Sizes are those of ball_and_stick_scale and ball_and_stick_bond_radius.
    No sphere or stick setting is written.
    '''
    cmd=_self
    s, selection = _prepare(selection, _self=cmd)[:2]
    mode = int(mode)
    if mode in (1, 2):
        cmd.hide("everything",s)
        cmd.unset("ball_and_stick_color",s)
        if mode == 2:
            cmd.set("ball_and_stick_color","atomic",s)
        cmd.show("ball_and_stick",s)
    cmd.delete(s)

def space_filling(selection='*', _self=cmd):
    '''
    Every atom as a sphere of its van der Waals radius, ligands too, in
    the colors the atoms have and at the user's sphere sizes.
    '''
    s = _prepare(selection, _self=_self)[0]
    _self.show('spheres', '?' + s)
    _self.delete(s)


def illustrated_atoms(selection='*', _self=cmd):
    '''
    "space filling" in the look "flat": plain colors inside outlines, like
    the drawings of the Molecule of the Month. The outlines are drawn in
    the viewport (viewport_outline) and when ray traced.
    '''
    space_filling(selection, _self=_self)
    look('flat', _self=_self)
    global _lit_by_preset
    _lit_by_preset = True


def licorice(selection='*', _self=cmd):
    '''
    Every bond as a smooth stick and every atom without a bond as a small
    ball, ligands too, at the user's stick sizes.
    '''
    s = _prepare(selection, _self=_self)[0]
    _self.show('licorice', '?' + s)
    _self.delete(s)


def bond_shell(selection='*', _self=cmd):
    '''
    The bonds of the protein as thin lines inside its half see-through
    surface, and the ligands as balls and sticks. The surface has the
    colors of the carbons under it.
    '''
    s, selection = _prepare(selection, _self=_self)[:2]

    _self.show('lines', 'polymer & ?' + s)
    _show_hetero(s, _self)
    _self.show('surface', 'polymer & ?' + s)
    _surface_like_carbons('?' + s, _self)
    _self.set('transparency', 0.5, s)
    _self.set('ambient_occlusion_mode', 0, selection)

    _self.delete(s)


def b_factor_putty(selection="(name CA+P)",_self=cmd):
    cmd=_self
    s, selection = _prepare(selection, _self=cmd)[:2]
    cmd.select(s,"(name CA+P) and ("+selection+") and present")
    cmd.show("cartoon",s)
    cmd.set("cartoon_flat_sheets",0,selection)
    cmd.cartoon("putty",s)
    cmd.delete(s)

def ligand_cartoon(selection="(all)",_self=cmd):
    cmd=_self
    s, selection = ligand_sites(selection, _self)[:2]
    cmd.set("cartoon_side_chain_helper",1,selection)
    cmd.hide("surface")
    cmd.delete(s)

def _surface_like_carbons(s, _self=cmd):
    # A surface drawn by a preset has, over each residue, the color of its
    # carbons, which is the color of its cartoon. The element colors of
    # the other atoms, from this preset or an earlier one, are for lines
    # and sticks. _prepare takes it back.
    space = {"colors": {}}
    # byres: a surface can end in the middle of a residue
    _self.iterate("(byres (("+s+") and rep surface)) and elem C",
                  "colors[model, segi, chain, resi] = color", space=space)
    _self.alter("("+s+") and rep surface and not elem C",
                "s.surface_color = colors.get((model, segi, chain, resi), color)",
                space=space)

def ligand_sites(selection="(all)",_self=cmd):
    cmd=_self
    try:
        s, selection, polar_contacts = _prepare(selection, _self=cmd)
        host = "_preset_host"
        solvent = "_preset_solvent"
        near_solvent = "_preset_solvent"
        lig = "_preset_lig"
        cmd.select(host,s+" and "+prot_and_dna_sele)
        cmd.select(solvent,s+" and "+solv_sele)
        cmd.select(lig,s+" and "+lig_sele)
        cmd.select(near_solvent,s+" and ("+solvent+" within 4 of "+lig+")")
        cmd.flag("ignore",host,"clear")
        cmd.flag("ignore",lig+"|"+solvent,"set")

        util.cbac("(("+s+") and "+by_element+")",_self=cmd)
        cmd.hide("everything",s)
        cmd.show("cartoon",host)
        cmd.show("lines","("+s+" and byres ("+host+" within 5 of "+lig+"))")
        cmd.show("surface","("+s+" and ((rep lines expand 4) within 6 of "+lig+"))")
        _surface_like_carbons(s, _self=cmd)
        cmd.set("two_sided_lighting",1) # global setting
        cmd.set("transparency",0,s)
        cmd.set("surface_quality",0, selection)

        _ball_and_stick_ligand(lig, _self=cmd)
        cmd.show("sticks",solvent+" and neighbor "+lig)
        cmd.show("lines","("+s+" and (rep lines extend 1) and "+lig+")")

        if cmd.count_atoms(lig):
            cmd.dist(polar_contacts,host+"|"+near_solvent,lig+"|"+near_solvent,mode=2,quiet=1,label=0,reset=1) # hbonds
            if polar_contacts in cmd.get_names():
                cmd.enable(polar_contacts)
                cmd.hide("labels",polar_contacts)
                cmd.show("dashes",polar_contacts)
        else:
            cmd.delete(polar_contacts)

        cmd.show("nb_spheres",lig+"|"+host+"|"+near_solvent)

        # add lines because nb_spheres won't show solvent with hydrogens
        cmd.show("lines", near_solvent)

        if cmd.count_atoms(lig):
            cmd.zoom(lig,3, animate=1)
        cmd.delete(host)
        cmd.delete(solvent)
        cmd.delete(near_solvent)
        cmd.delete(lig)
    finally:
        pass

    return s, selection, polar_contacts

def ligand_sites_hq(selection="(all)",_self=cmd):
    cmd=_self
    s, selection = ligand_sites(selection, _self)[:2]
    cmd.set("surface_quality","1",selection)
    cmd.set("surface_type",0,selection)
    cmd.delete(s)

def ligand_sites_trans(selection="(all)",_self=cmd):
    cmd=_self
    s, selection = ligand_sites(selection, _self)[:2]
    cmd.show("sticks",s+" and rep lines")
    cmd.hide("lines",s+" and rep lines")
    cmd.set("transparency","0.33",s)
    cmd.set("surface_type",0,selection)
    cmd.set("surface_quality",0,selection)
    cmd.delete(s)

def ligand_sites_trans_hq(selection="(all)",_self=cmd):
    cmd=_self
    s, selection = ligand_sites(selection, _self)[:2]
    cmd.show("sticks",s+" and rep lines")
    cmd.hide("lines",s+" and rep lines")
    cmd.set("transparency","0.33",s)
    cmd.set("surface_type",0,selection)
    cmd.set("surface_quality",1,selection)
    cmd.delete(s)

def ligand_sites_mesh(selection="(all)",_self=cmd):
    cmd=_self
    s, selection = ligand_sites(selection, _self)[:2]
    cmd.show("sticks",s+" and rep lines")
    cmd.hide("lines",s+" and rep lines")
    cmd.set("surface_type","2",selection)
    cmd.set("surface_quality","0",selection)
    cmd.delete(s)

def ligand_sites_dots(selection="(all)",_self=cmd):
    cmd=_self
    s, selection = ligand_sites(selection, _self)[:2]
    cmd.show("sticks",s+" and rep lines")
    cmd.hide("lines",s+" and rep lines")
    cmd.set("surface_type","1",selection)
    cmd.set("surface_quality","1",selection)
    cmd.delete(s)

def technical(selection="(all)",_self=cmd):
    cmd=_self
    s, selection, polar_contacts = _prepare(selection, _self=cmd)
    # the protein keeps its colors: only ligands and non-carbon atoms
    util.cbc("("+lig_sele+" and ("+s+") and not polymer)",_self=cmd)
    util.cbac("(("+s+") and "+by_element+")",_self=cmd)
    cmd.show("nonbonded",s)
    cmd.show("lines","((("+s+") and not "+lig_sele+") extend 1)")
    _ball_and_stick_ligand("("+lig_sele+" and ("+s+"))", _self=cmd)
    cmd.show("cartoon",s)
    cmd.dist(polar_contacts,s,s,mode=2,label=0,reset=1) # hbonds
    if polar_contacts in cmd.get_names():
        cmd.enable(polar_contacts)
        cmd.set("dash_width",1.5,polar_contacts)
        cmd.hide("labels",polar_contacts)
        cmd.show("dashes",polar_contacts)
    cmd.show("nonbonded","(("+lig_sele+"|resn HOH+WAT+H2O) and ("+s+"))")
    cmd.delete(s)

def pretty_solv(selection="(all)",_self=cmd):
    pretty(selection, solv=True, _self=_self)

def pretty(selection="(all)", *, solv=False, _self=cmd):
    cmd=_self
    s, selection = _prepare(selection, _self=cmd)[:2]
    cmd.dss(s,preserve=1)
    cmd.cartoon("auto",s)
    cmd.show("cartoon",s)
    if solv:
        cmd.show("licorice", f"({wat_sele}) and ?{s}")
    _ball_and_stick_ligand(f"({lig_sele}) and ?{s}", _self=cmd)
    # the protein keeps its colors: only ligands, not a modified residue
    util.cbc("("+lig_sele+" and ("+s+") and not polymer)",_self=cmd)
    util.cbac("("+lig_sele+" and ("+s+") and not elem C)",_self=cmd)
    cmd.set("cartoon_highlight_color",-1,selection)
    cmd.set("cartoon_fancy_helices",0,selection)
    cmd.set("cartoon_smooth_loops",0,selection)
    cmd.set("cartoon_flat_sheets",1,selection)
    cmd.set("cartoon_side_chain_helper",0,selection)
    cmd.delete(s)

pretty_no_solv = pretty

def pub_solv(selection="(all)",_self=cmd):
    publication(selection, solv=True, _self=_self)

def publication(selection="(all)", *, solv=False, _self=cmd):
    cmd=_self
    pretty(selection, solv=solv, _self=_self)
    s, selection = get_sname_oname_dname(selection, _self=_self)[:2]
    cmd.set("cartoon_smooth_loops",1,selection)
    cmd.set("cartoon_highlight_color","grey50",selection)
    cmd.set("cartoon_fancy_helices",1,selection)
    cmd.set("cartoon_flat_sheets",1,selection)
    cmd.set("cartoon_side_chain_helper",0,selection)
    cmd.delete(s)

pub_no_solv = publication

def publication_green(selection="(all)", _self=cmd):
    '''
    "publication" with each chain in shades of green, light to dark, in
    place of the rainbow. Solvent in the selection is shown.
    '''
    publication(selection, solv=True, _self=_self)
    util.shades("forest", "elem C and (%s) and not %s" % (selection, lig_sele),
                _self=_self)

def default(selection="(all)",_self=cmd):
    cmd=_self
    s, selection = _prepare(selection, _self=cmd)[:2]
    cmd.show("lines",s)
    cmd.show("nonbonded",s)
    # the carbons keep their color, and with them the cartoon
    util.cnc("(("+s+") and "+by_element+")",_self=cmd)
    cmd.delete(s)


def interface(selection='*', _self=cmd):
    '''
    Protein-Protein interface preset, mimics the BioLuminate preset
    '''
    s = _prepare(selection, _self=_self)[0]

    # temporary selection names
    s_interface = _self.get_unused_name('_iface')

    # interface atoms
    _self.select(s_interface, '?%s & (%s)' % (s, ' '.join(
        '((chain "%s") around 4.5) ' % (chain)
        for chain in _self.get_chains(s))), 0)

    # non-carbon by element, for the sticks
    _self.color('atomic', '?%s & %s' % (s, by_element))

    # Change everything to cartoons
    _self.show_as('cartoon', s)

    # interface residues as sticks
    _self.show('sticks', 'byres ?' + s_interface)
    _self.show('nb_spheres', '?' + s_interface)

    # delete temporary selections
    _self.delete(s_interface)
    _self.delete(s)


def _units(s, _self=cmd):
    '''
    The polymer chains of the named selection `s` as (selection, chain)
    pairs, one per object and chain.
    '''
    return [
        ('(?%s & %%%s & polymer & chain "%s")' % (s, model, chain), chain)
        for model in _self.get_object_list('?' + s) or ()
        for chain in _self.get_chains('?%s & %%%s & polymer' % (s, model))
    ]


def _contacts(name, pairs, _self=cmd):
    '''
    Polar contacts between each pair of selections, as dashes without
    labels in one measurement object.
    '''
    for i, (a, b) in enumerate(pairs):
        # zoom=0: a preset of this kind leaves the camera where it is
        _self.dist(name, a, b, mode=2, quiet=1, label=0, reset=not i, zoom=0)
    if name in _self.get_names():
        _self.enable(name)
        _self.hide('labels', name)
        _self.show('dashes', name)


def interaction(selection='*', _self=cmd):
    '''
    Protein-protein interaction: every chain as a surface in the colors
    of its carbons, and orange where it is within 4.5 A of another chain.
    The colors of the atoms stay: the orange is the surface's own.
    '''
    s = _prepare(selection, _self=_self)[0]

    _self.show('surface', 'polymer & ?' + s)
    _show_hetero(s, _self)
    _self.color('atomic', '(organic | inorganic) & ?%s & !(elem C)' % (s))
    _surface_like_carbons('?' + s, _self)
    for unit, _ in _units(s, _self):
        _self.set('surface_color', 'orange',
                  'byres (%s within 4.5 of (polymer & ?%s & !%s))'
                  % (unit, s, unit))

    _self.delete(s)


# The start of framework 2 of an antibody variable domain: heavy chains and
# single-domain antibodies (W-V-R-Q-A-P-G, W-F-R-Q-A-P-G, mouse W-V-K-Q-R-P-G),
# light chains (kappa W-Y-Q-Q-K-P-G, lambda W-Y-Q-Q-L-P-G).
_heavy_re = 'W[VIFY][RK]Q.PG'
_light_re = 'W[YFL][QLH]Q.[PSA]G'


def antibody(selection='*', _self=cmd):
    '''
    Antibody with its antigen: the antibody as cartoon in the colors it
    has; the antigen as a surface in its colors with the epitope in orange;
    the residues of the antibody that touch the antigen as sticks; the
    polar contacts between the two as dashes.

    Antibody chains are found by the conserved start of framework 2 in
    their sequence; a chain named H or L fills a role that the sequences
    left empty. Without any antibody chain this is "interaction".
    '''
    import re
    s, selection, dname = _prepare(selection, _self=_self)
    heavy, light, other = [], [], []
    for unit, chain in _units(s, _self):
        lines = _self.get_fastastr(unit).splitlines()
        sequence = ''.join(x for x in lines if not x.startswith('>'))
        if re.search(_heavy_re, sequence):
            heavy.append(unit)
        elif re.search(_light_re, sequence):
            light.append(unit)
        else:
            other.append((unit, chain))
    for role, name in ((heavy, 'H'), (light, 'L')):
        if not role:
            role.extend(unit for unit, chain in other if chain == name)
    antigen = [unit for unit, chain in other if unit not in heavy + light]
    if not heavy and not light:
        print(' preset.antibody: no antibody chain found, showing "interaction".')
        _self.delete(s)
        return interaction(selection, _self=_self)

    ab = '(%s)' % ' | '.join(heavy + light)
    ag = '(%s)' % (' | '.join(antigen) or 'none')
    epitope = '(%s within 4.5 of %s)' % (ag, ab)
    paratope = '(%s within 4.5 of %s)' % (ab, ag)
    _self.show('surface', ag)
    _surface_like_carbons(ag, _self)
    # the orange is the surface's own: the atoms keep their colors
    _self.set('surface_color', 'orange', 'byres ' + epitope)
    # element colors only on what is drawn as sticks
    _self.color('atomic', '((byres %s) | ((organic | inorganic) & ?%s)) & !(elem C)'
                % (paratope, s))

    _self.show('cartoon', ab)
    _show_hetero(s, _self)
    _self.set('cartoon_side_chain_helper', 1, selection)
    _self.show('sticks', 'byres ' + paratope)
    _contacts(dname, [(paratope, epitope)], _self)

    _self.delete(s)


# The rows of the Transparency menu. representation: its setting
TRANSPARENCY = {
    'cartoon': 'cartoon_transparency',
    'spheres': 'sphere_transparency',
    'surface': 'transparency',
    'ball and stick': 'ball_and_stick_transparency',
}


def transparency(representation, value, selection='*', _self=cmd):
    '''
    A row of the Transparency menu: one representation of every object
    the selection is in gets the transparency `value` (0 is opaque), on
    all of its atoms. Nothing is shown, hidden or colored, and the other
    representations keep theirs. The next preset takes it back.
    '''
    name = TRANSPARENCY[representation]
    for obj in _self.get_object_list(selection) or ():
        if representation != 'ball and stick':  # that one has no atom level
            _self.unset(name, '(%' + obj + ')')  # what a preset set on atoms
        _self.set(name, value, obj)


def cartoon_transparency(value, selection='*', _self=cmd):
    '''
    transparency('cartoon', value, selection): the name it had until 4.83.
    '''
    transparency('cartoon', value, selection, _self=_self)


def cartoon_style(style, selection='*', _self=cmd):
    '''
    The cartoon rows of the show menu: shows the cartoon of the selection
    as "default", with the helices as "cylinders", as a wire mesh of
    either ("wired cartoon", "wired cylinders") or as "spring" (one thick
    round tube along the backbone, so that a helix is a spring). Every
    style says all of it: none keeps the wire or the cylinders of the last.
    '''
    names = ' '.join(_self.get_object_list(selection) or ())
    if not names:
        return
    _self.cartoon('tube' if style == 'spring' else 'auto', selection)
    # global, the cartoon builder reads no other level: line strips
    # instead of triangle strips
    _self.set('cartoon_debug', 3 if 'wire' in style else 0)
    _self.set('cartoon_cylindrical_helices', int('cylinders' in style), names)
    if style == 'spring':
        _self.set('cartoon_tube_radius', 0.8, names)
    else:
        _self.unset('cartoon_tube_radius', names)
    _self.show('cartoon', selection)


def classified(selection='*', _self=cmd):
    '''
    Equivalent of "auto_show_classified" setting. Sets representations
    according to atom classification ("auto_classify_atoms"). Does not
    change any colors or settings.
    '''
    s = _prepare(selection, _self=_self)[0]

    _self.show_as('cartoon', 'polymer & %' + s)
    _self.show_as('ball_and_stick', 'organic & %' + s)
    _self.show_as('spheres', 'inorganic & %' + s)

    _self.delete(s)


def glass(selection='*', _self=cmd):
    '''
    Cartoon and ligand sticks inside a transparent surface that gets
    denser toward its edges, like glass. The surface has the colors of
    the carbons under it.
    '''
    s, selection = _prepare(selection, _self=_self)[:2]

    # element colors only on what is drawn as sticks, not under the surface
    _self.color('atomic', '(organic | inorganic) & ?%s & !(elem C)' % (s))

    _self.show('cartoon', 'polymer & ?' + s)
    _show_hetero(s, _self)
    _self.show('surface', 'polymer & ?' + s)
    _surface_like_carbons('?' + s, _self)
    _self.set('transparency', 0.6, s)
    _self.set('ray_transparency_oblique', 1) # global
    # the shade of the look "soft" in the pockets: black blotches on glass
    _self.set('ambient_occlusion_mode', 0, selection)

    _self.delete(s)


def balls_in_glass(selection='*', _self=cmd):
    '''
    The atoms as balls and sticks inside a surface of which only the rim
    shows: what the molecule is made of, in its outline. After the
    gallery picture "Complex Stylized Protein"; reads on small proteins.
    '''
    s, selection = _prepare(selection, _self=_self)[:2]

    _self.show('ball_and_stick', '?' + s)
    _self.show('surface', 'polymer & ?' + s)
    _surface_like_carbons('?' + s, _self)
    _self.set('transparency', 0.6, s)
    _self.set('ray_transparency_oblique', 1) # global
    _self.set('ray_transparency_oblique_power', 20) # global: the rim only
    _self.set('ambient_occlusion_mode', 0, selection)

    _self.delete(s)


def cylinders(selection='*', _self=cmd):
    '''
    "publication" with the helices as cylinders: a schematic drawing.
    '''
    publication(selection, solv=True, _self=_self)
    for name in _self.get_object_list(selection) or ():
        _self.set('cartoon_cylindrical_helices', 1, name)


def depth_fog(on, _self=cmd):
    '''
    The fog row of the light menu: what is far away fades into the
    background, on top of any look. The looks with an outline turn it off.
    '''
    _self.set('depth_cue', int(on))


def glow(on, _self=cmd):
    '''
    The glow row of the light menu: a halo in the colors of what is drawn,
    on top of any look. In the viewport and in saved pictures, drawn or ray
    traced, at any size.
    '''
    _self.set('glow', int(on))


def wire(selection='*', style='wired cartoon', _self=cmd):
    '''
    Cartoon as a wire mesh, and ligand sticks.
    '''
    s = _prepare(selection, _self=_self)[0]

    _self.color('atomic', '?%s & %s' % (s, by_element))

    cartoon_style(style, 'polymer & ?' + s, _self=_self)
    _show_hetero(s, _self)

    _self.delete(s)


def wired_cylinders(selection='*', _self=cmd):
    '''
    "wire" with the helices as cylinders.
    '''
    wire(selection, 'wired cylinders', _self=_self)


def spring(selection='*', _self=cmd):
    '''
    Cartoon as one thick round tube along the backbone, so that a helix
    is a spring; and ligand sticks.
    '''
    s = _prepare(selection, _self=_self)[0]

    cartoon_style('spring', 'polymer & ?' + s, _self=_self)
    _show_hetero(s, _self)

    _self.delete(s)


def illustration(selection='*', surface=1, _self=cmd):
    '''
    Cartoon inside a faint surface, and the look "flat": ray traced, a
    colored line drawing like the pictures of proteinbase.
    '''
    s, selection = _prepare(selection, _self=_self)[:2]

    _self.show('cartoon', 'polymer & ?' + s)
    _show_hetero(s, _self)
    if surface:
        _self.show('surface', 'polymer & ?' + s)
        _surface_like_carbons('?' + s, _self)
        _self.set('transparency', 0.85, s)
        _self.set('ambient_occlusion_mode', 0, selection)
    look('flat', _self=_self) # the picture is its outline
    global _lit_by_preset
    _lit_by_preset = True

    _self.delete(s)


def contour_cartoon(selection='*', _self=cmd):
    '''
    "illustration" without the surface: the cartoon in outlines.
    '''
    illustration(selection, 0, _self=_self)


def surface(selection='*', material='clay', _self=cmd):
    '''
    The protein as a surface in one of the materials of SURFACES, with the
    ligands as balls and sticks. The surface keeps the colors of the
    carbons under it. The next preset takes all of it back; a row of the
    light menu replaces the light and leaves the surface.
    '''
    s, selection = _prepare(selection, _self=_self)[:2]
    light, shape, transparency = SURFACES[material]

    _self.show('surface', 'polymer & ?' + s)
    _surface_like_carbons('?' + s, _self)
    _show_hetero(s, _self)
    for key, value in shape.items():
        _self.set(key, value, selection)
    if transparency:
        _self.set('transparency', transparency, s)
        # denser where it turns away from the eye, and lit from inside too
        _self.set('ray_transparency_oblique', 1) # global
        _self.set('ray_transparency_oblique_power', 3) # global
        _self.set('two_sided_lighting', 1) # global
    look(material, _self=_self)
    global _lit_by_preset
    _lit_by_preset = True

    _self.delete(s)


solvent = False  # the solvent row of the preset menu


def from_menu(name, selection='*', *args, _self=cmd):
    '''
    A row of the preset menu: preset `name`, without the solvent unless the
    menu's "show solvent" row was used. "default" shows everything.
    '''
    if not solvent and name != 'default':
        _self.hide('everything', '(%s) & solvent' % (selection))
        selection = '(%s) & !solvent' % (selection)
    globals()[name](selection, *args, _self=_self)


def show_solvent(show, selection='*', _self=cmd):
    '''
    The solvent row of the preset menu: show or hide the solvent now, and
    keep it that way in the presets picked from the menu afterwards.
    '''
    global solvent
    solvent = bool(show)
    if solvent:
        _self.show('licorice', '(%s) & solvent' % (selection))
    else:
        _self.hide('everything', '(%s) & solvent' % (selection))


# Looks: light and outline of the whole scene (global settings). They are
# the last group of the preset menu. The outline is drawn in ray-traced
# images and, while viewport_outline is on, in the viewport; its color is
# the default "front", which contrasts with the background, so a look
# works on any background and sets none.
_outline = dict(depth_cue=0, ray_trace_mode=1, antialias=2)
LOOKS = {
    'default': {},
    # matte, the Rubber light of the Lighting plugin
    'figure': dict(_outline, ambient=0.05, direct=0.2, reflect=0.5,
                   shininess=10, power=1.67),
    # light from eight sides and soft shadows, after ChimeraX "lighting soft"
    # and the pockets of a surface in shade: ambient occlusion, at a scale
    # of 16 where the default 25 paints them black. A surface is built
    # again when the look changes, and that takes longer (1aon: 6 to 7 s
    # without, 7 to 10 s with).
    'soft': dict(_outline, light_count=8, ambient=0.35, direct=0, reflect=0.9,
                 spec_count=1, shininess=10, specular=0.1,
                 ray_shadow_decay_factor=0.1, ray_shadow_decay_range=2,
                 ambient_occlusion_mode=1, ambient_occlusion_scale=16),
    # unshaded colors as they are; outlines also around transparent things
    'flat': dict(_outline, ambient=1, direct=0, reflect=0, specular=0,
                 ray_shadow=0, ray_trace_trans_cutoff=1),
    # bright colors in four steps inside thick outlines, like a comic; the
    # viewport draws the steps too (ray_trace_mode_3 in anaglyph_header.fs)
    'comic': dict(_outline, ray_trace_mode=3, antialias=1, ambient=0.5,
                  direct=0.6, reflect=0.3, specular=0, ray_shadow=0),
    # black outlines on white and nothing else, a line drawing
    'sketch': dict(_outline, ray_trace_mode=2),
    # the X-Ray light of the Lighting plugin
    'x-ray': dict(ambient=1, direct=-0.6, reflect=-0.6, shininess=0,
                  specular=0),
    # Three lights as photographers set them: a key light high on the left,
    # a weak fill from the right, a rim light from behind for the outline.
    'studio': dict(light_count=4, light=[-0.55, -0.7, -0.6],
                   light2=[0.7, -0.1, -0.7], light3=[0.2, -0.3, 0.9],
                   ambient=0.18, direct=0.25, reflect=0.75, specular=0.6,
                   shininess=40),
    # one light from straight above: a strong shadow on the floor of "stage"
    'top light': dict(light_count=2, light=[-0.15, -1.0, -0.35], ambient=0.3,
                      direct=0.15, reflect=0.8, ray_shadow=1),
    # the same from four lights ten degrees apart: the shadow has a soft
    # edge, and the ray tracer takes three to four times as long
    'soft shadow': dict(light_count=5, light=[-0.15, -1.0, -0.35],
                        light2=[-0.3, -1.0, -0.25], light3=[0.0, -1.0, -0.45],
                        light4=[-0.05, -1.0, -0.2], ambient=0.3, direct=0.15,
                        reflect=0.8, ray_shadow=1),
}


# Surface looks, the rows "surface look" of the preset menu: a material for
# the surface of the protein. name: (light of the whole scene, settings of
# the objects, transparency of the surface). The rounded ones are the grid
# surface with a probe of 3 A: at that probe the surface of dots has
# triangles one can see.
_round = dict(surface_type=7, solvent_radius=3.0)
SURFACES = {
    # polished plastic: a small, strong highlight
    'glossy': (dict(spec_reflect=2, spec_power=300, shininess=90,
                    ambient=0.3, ray_shadow=0), {}, 0),
    # tinted glass: see-through in the middle, dense at the rim
    'candy glass': (dict(ambient=0.45, spec_reflect=1.5, spec_power=200,
                         ray_shadow=0), _round, 0.55),
    # milk glass: the ligand is a shape behind it, and nothing shines
    'frosted': (dict(ambient=0.45, specular=0, ray_shadow=0), _round, 0.3),
    # matte and soft, its pockets in shade
    'clay': (dict(specular=0.15, ambient=0.5, direct=0.5, ray_shadow=0,
                  ambient_occlusion_mode=1, ambient_occlusion_scale=16),
             _round, 0),
}
_LIGHTS = dict(LOOKS, **{name: s[0] for name, s in SURFACES.items()})


# Color themes: one soft color for the protein, one that stands out for the
# carbons of the ligands, and a two-color background that goes with them.
# Unlike a look or a preset, a theme sets colors and the background, and
# nothing else; it combines with any of them.
THEMES = {  # name: (protein, ligand carbons, background top, bottom)
    'clay': ('0xE9C9A8', '0xC8553D', '0xF7EFE6', '0xEBDCCB'),
    'blue': ('0x8EC5E8', '0xE8D44A', '0xEAF4FB', '0xD6E8F5'),
    'sage': ('0xA9C4B0', '0x4F7C8A', '0xF6F6F1', '0xE4E8E0'),
    'mint': ('0xA8D5BA', '0x2F6F5E', '0xF4FBF7', '0xE3F2EA'),
    'night': ('0x7FA6E8', '0xF0A050', '0x1B2338', '0x0D1220'),
    'graphite': ('0xC9CDD2', '0xF2B84B', '0x4A4D52', '0x1C1D20'),
    'forest': ('0xB7E0A5', '0xF2C14E', '0x1F4A33', '0x0B2014'),
}


def theme(name, selection='*', _self=cmd):
    '''
    Color the protein and the ligands of `selection` and set the background
    as THEMES[name] says.
    '''
    protein, ligand, top, bottom = THEMES[name]
    _self.color(protein, '(%s) and polymer' % selection)
    _self.color(ligand, '(%s) and organic and elem C' % selection)
    _self.set('bg_rgb', top)  # fog and the outline color follow it
    _self.set('bg_rgb_top', top)
    _self.set('bg_rgb_bottom', bottom)
    _self.set('bg_gradient', 1)


def look(name, _self=cmd):
    '''
    Give the whole scene the light and outline of LOOKS[name], or the
    light of a surface look. The background stays as it is.
    '''
    global _lit_by_preset
    _lit_by_preset = False
    for key in {key for settings in _LIGHTS.values() for key in settings}:
        _self.unset(key)
    for key, value in _LIGHTS[name].items():
        _self.set(key, value)
