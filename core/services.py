"""
Lógica de negocio desacoplada de las vistas.
"""
from .models import Partido


def calcular_tabla(torneo):
    """
    Calcula la tabla de posiciones de un torneo a partir de los partidos
    con estado 'con_resultado'. Aplica las reglas de puntuación del torneo
    (puntos base + bonus ofensivo y defensivo).

    Retorna una lista de dicts ordenada por puntos desc, diferencia de puntos desc.
    """
    equipos = {e.id: e for e in torneo.equipos.all()}
    partidos = Partido.objects.filter(torneo=torneo, estado='con_resultado')

    tabla = {
        eid: {
            'equipo': equipo,
            'pj': 0, 'pg': 0, 'pe': 0, 'pp': 0,
            'pf': 0, 'pc': 0,
            'bonus_of': 0, 'bonus_def': 0,
            'puntos': 0,
        }
        for eid, equipo in equipos.items()
    }

    for p in partidos:
        lid = p.equipo_local_id
        vid = p.equipo_visitante_id
        pl = p.puntos_local or 0
        pv = p.puntos_visitante or 0
        tl = p.tries_local or 0
        tv = p.tries_visitante or 0

        if pl > pv:
            res = {lid: 'victoria', vid: 'derrota'}
            perdedor_id, ganador_pts, perdedor_pts = vid, pl, pv
        elif pl == pv:
            res = {lid: 'empate', vid: 'empate'}
            perdedor_id = None
        else:
            res = {lid: 'derrota', vid: 'victoria'}
            perdedor_id, ganador_pts, perdedor_pts = lid, pv, pl

        pts_base = {
            'victoria': torneo.puntos_victoria,
            'empate': torneo.puntos_empate,
            'derrota': torneo.puntos_derrota,
        }

        for eid, pts_eq, tries_eq, pts_rival in [
            (lid, pl, tl, pv),
            (vid, pv, tv, pl),
        ]:
            if eid not in tabla:
                continue
            row = tabla[eid]
            row['pj'] += 1
            row['pf'] += pts_eq
            row['pc'] += pts_rival

            resultado = res[eid]
            if resultado == 'victoria':
                row['pg'] += 1
            elif resultado == 'empate':
                row['pe'] += 1
            else:
                row['pp'] += 1

            pts = pts_base[resultado]

            # Bonus ofensivo
            bo = _bonus_ofensivo(torneo, pts_eq, tries_eq, pts_rival)
            if bo:
                row['bonus_of'] += bo
                pts += bo

            row['puntos'] += pts

        # Bonus defensivo: solo para el perdedor
        if perdedor_id and perdedor_id in tabla:
            margen = ganador_pts - perdedor_pts
            bd = _bonus_defensivo(torneo, margen)
            if bd:
                tabla[perdedor_id]['bonus_def'] += bd
                tabla[perdedor_id]['puntos'] += bd

    return sorted(tabla.values(), key=lambda r: (-r['puntos'], -(r['pf'] - r['pc'])))


def _bonus_ofensivo(torneo, pts_equipo, tries_equipo, pts_rival):
    crit = torneo.bonus_ofensivo_criterio
    umbral = torneo.bonus_ofensivo_umbral
    bonus = torneo.bonus_ofensivo_puntos
    if crit == 'ninguno' or not umbral or not bonus:
        return 0
    if crit == 'tries' and tries_equipo >= umbral:
        return bonus
    if crit == 'margen' and (pts_equipo - pts_rival) >= umbral:
        return bonus
    return 0


def _bonus_defensivo(torneo, margen):
    crit = torneo.bonus_defensivo_criterio
    umbral = torneo.bonus_defensivo_umbral
    bonus = torneo.bonus_defensivo_puntos
    if crit == 'ninguno' or not umbral or not bonus:
        return 0
    if crit == 'margen_derrota' and margen <= umbral:
        return bonus
    return 0
