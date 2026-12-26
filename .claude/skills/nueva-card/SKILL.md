---
name: nueva-card
description: Crea una card de azulejos para el README del perfil de GitHub (alvaroauth/alvaroauth) y la agrega en su sección. Usar cuando el usuario pida agregar, crear, cambiar o rehacer una card de su readme, o sumar un repo, materia o proyecto a su perfil.
---

# Nueva card para el README del perfil

Cada card son dos SVG (`assets/azulejos/claro/X.svg` y `oscuro/X.svg`) y una línea en `README.md` del repo `alvaroauth/alvaroauth`. `.claude/skills/nueva-card/card.py`, en ese mismo repo, hace las tres cosas con la misma tipografía (C059), medidas y colores que las demás.

## Pasos

1. **Clonar el perfil** en una carpeta temporal (no hay copia local) y pararse ahí:
   `git clone git@github.com:alvaroauth/alvaroauth.git perfil`
2. **Mirar el repo a linkear**: que exista y sea público (`gh repo view alvaroauth/REPO --json visibility,description`). Si es privado, avisar: el link daría 404 a los demás.
3. **Elegir la paleta** según la sección:

   | Sección | Paleta |
   |---|---|
   | Proyectos | `marron` (con `--proyecto`) |
   | Primer año, 2.º semestre | `verde` |
   | Segundo año, 1.er semestre | `azul` |
   | Segundo año, 2.º semestre | `rojo` |
   | Tercer año, 1.er semestre | `celeste` |
   | Tercer año, 2.º semestre | `violeta` |
   | Programación competitiva | `gris` |

   Sección nueva: agregar una paleta de 4 tonos (de oscuro a claro) en `PALETAS` y el título con su `<p>` en el README.
4. **Elegir dos motivos** de las cards actuales; el script les cambia el color. Verlos con `python3 .claude/skills/nueva-card/card.py --ver /ruta/temporal/cards.png`. Que la combinación no repita la de otra card de la misma sección.
5. **Generar**:

   ```bash
   python3 .claude/skills/nueva-card/card.py --archivo la-joyita --titulo "La Joyita" \
     --texto "Notebook para programación competitiva" --paleta gris --motivos pc:a ttps:b \
     --repo La-Joyita --despues-de icpc --muestra /ruta/temporal/muestra
   ```

   - `--texto` acepta una o dos líneas, cada una entre comillas.
   - `--alta`: si la card de al lado tiene 2 líneas y esta 1, para que midan igual.
   - `--proyecto`: medidas de la sección Proyectos. Ahí la segunda línea es la materia, y el alt se pasa a mano: `--alt "Nombre: Qué hace. Hecho para Materia"`.
   - `--despues-de`: card detrás de la cual va en el README. Sin eso, solo imprime la línea.
   - `--pisar`: para rehacer una card que ya existe.
6. **Mirar** `muestra-claro.png` y `muestra-oscuro.png` antes de subir: que el texto entre y que el dibujo combine con la card de al lado.
7. **Subir** solo si el usuario pidió que quede en su perfil. Commit en español, como los otros: `Agrega la card de X`.

## Tener en cuenta

- Esta skill está en el repo y copiada en `~/.claude/skills/nueva-card`. Si se cambia, actualizar las dos.
- Título corto (en las materias, la sigla) y descripción sin punto final, salvo en Proyectos.
- Si el script dice que algo no entra, acortar el texto o partirlo en dos líneas. No achicar la letra.
- Las cards van de a dos por fila en pantallas anchas: el orden del README decide cuál queda al lado de cuál.
