# Validación de diagramas F1/F2/F3 - 2026-12-02

## Alcance

Se recompilaron las fuentes PlantUML afectadas de F1/F2/F3 y sus SVG homónimos:
los 8 `.puml` de `docs/follow-ups/`, los 9 de `docs/architecture/views/`,
`docs/design/collaboration/DCOL-CU04-02.puml` y
`docs/design/sequence/DS-CU04-02.puml` (17 pares). No se modificaron PDFs.

## Compilación

```text
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/workspace" -w /workspace plantuml/plantuml:1.2026.10 -tsvg docs/follow-ups/*.puml docs/architecture/views/*.puml docs/design/collaboration/DCOL-CU04-02.puml docs/design/sequence/DS-CU04-02.puml
```

Resultado: `PASS`, código de salida 0, sin advertencias observadas. La imagen
usa PlantUML 1.2026.10 y Java 21.

## Validaciones

```text
xmllint --noout docs/follow-ups/*.svg docs/architecture/views/*.svg docs/design/collaboration/DCOL-CU04-02.svg docs/design/sequence/DS-CU04-02.svg
node --input-type=module -e "import fs from 'node:fs'; import path from 'node:path'; /* verifica cada .puml con SVG homónimo y <?plantuml 1.2026.10?> */"
git diff --check
```

Resultado: `PASS` para XML, existencia de SVG, metadato `<?plantuml 1.2026.10?>`
y espacios. Los enlaces relativos de los documentos F3 y de este informe también
resuelven. Las pantallas SVG conceptuales no se consideran salidas PlantUML.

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
