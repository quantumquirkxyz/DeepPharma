# Validación de diagramas F1/F2/F3 - 2026-12-02

## Alcance

Se recompilaron las fuentes PlantUML vigentes de arquitectura y diseño y sus SVG
homónimos. Los artefactos históricos de `docs/follow-ups/` fueron retirados en
la purga documental y ya no forman parte de esta validación. No se modificaron
los nueve libros preservados en `docs/academic_docs/books/`.

## Compilación

```text
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" -w /workspace plantuml/plantuml:1.2026.10 -tsvg docs/architecture/views/*.puml docs/design/*/*.puml
```

Resultado: `PASS`, código de salida 0, sin advertencias observadas. La imagen
usa PlantUML 1.2026.10 y Java 21.

## Validaciones

```text
xmllint --noout docs/architecture/views/*.svg docs/design/*/*.svg
node --input-type=module -e "import fs from 'node:fs'; import path from 'node:path'; /* verifica cada .puml con SVG homónimo y <?plantuml 1.2026.10?> */"
git diff --check
```

Resultado: `PASS` para XML, existencia de SVG, metadato `<?plantuml 1.2026.10?>`
y espacios. Las pantallas SVG conceptuales no se consideran salidas PlantUML.

## Decisiones verificadas

- El MVP de CU-03 es síncrono y usa solo `PENDIENTE`, `EJECUTANDO`, `COMPLETADO`
  y `FALLIDO`; estados/infraestructura futura están marcados `<<propuesto>>` o
  `<<diferido>>`.
- F2/F3 distinguen `ERROR` de `VACIO` tras el cambio a `MEDIO`.
- La prioridad nivel/cobertura/probabilidad es criterio candidato; ADR-057 solo
  acepta la fórmula base de cobertura y deja parámetros operativos pendientes.

Además, para cubrir cualquier fuente F1/F2 ya modificada en el árbol, se compiló:

```text
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" -w /workspace plantuml/plantuml:1.2026.10 -tsvg docs/design/*/*.puml
xmllint --noout docs/design/*/*.svg
```

Resultado: `PASS`; 15 fuentes de diseño, SVG XML válido y metadato PlantUML
`1.2026.10` en todos los pares. No se generaron temporales ni se modificaron PDFs.
