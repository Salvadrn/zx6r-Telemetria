# Bitácora de cambios

Cada cambio al repo, con el porqué. La entrada más nueva va hasta arriba. Las reglas están en [CLAUDE.md](CLAUDE.md).

Formato de cada entrada:

```
## AAAA-MM-DD · Título corto
- **Dónde:** qué computadora o sesión
- **Qué:** lo que se hizo (archivos, ramas, comandos)
- **Por qué:** la razón
- **Pendiente:** lo que falta, si algo
```

---

## 2026-12-19 · Bitácora e instrucciones pasadas a `main` y subidas a GitHub
- **Dónde:** PC con Windows.
- **Qué:** se pasó la rama `bitacora` a `main` sin merge commit (fast-forward: `main` no tenía cambios nuevos), se borró la rama `bitacora`, que ya no hacía falta, y se subió `main` a GitHub con este registro incluido.
- **Por qué:** el dueño lo pidió, para que las sesiones de la Mac también vean `CLAUDE.md` y esta bitácora. En la Mac, haz `git pull` antes de trabajar.

## 2026-12-19 · Se empezó la bitácora y las instrucciones para Claude
- **Dónde:** PC con Windows, rama `bitacora`.
- **Qué:** se agregaron `CLAUDE.md` (reglas para Claude) y este archivo, `BITACORA.md`.
- **Por qué:** el dueño trabaja con Claude en varias sesiones y en dos computadoras, y quiere que todas sepan qué se modificó y por qué.

## 2026-12-19 · Repo clonado en la PC con Windows
- **Dónde:** PC con Windows.
- **Qué:** se clonó el repo en `C:\Users\Marti\OneDrive\Escritorio\zx6r-Telemetria`, al día con `main` (último commit `ed90931`). Esa carpeta ya existía, pero vacía: eran carpetas sueltas de un clonado que falló el 2026-12-17, sin ningún archivo, y se borraron antes de clonar.
- **Por qué:** el dueño va a trabajar el repo desde esta PC.
- **Ojo:** en esta PC hay otra copia, vieja, en `C:\Users\Marti\GitHub\zx6r-Telemetria` (13 commits atrás, sin cambios propios). Se dejó como estaba; la que se usa es la del Escritorio.
