# Simulador de ecosistema

Simulador 2D de herbivoros y carnivoros en Python. El nucleo del mundo no depende de redes neuronales ni de supervisores, pero expone puntos de extension para incorporarlos sin reescribir las reglas basicas.

## Ejecutar

Desde esta carpeta:

```powershell
python main.py
```

La simulacion imprime metricas cada diez pasos. Para abrir una ventana 2D animada:

```powershell
python main.py --visual --steps 100
```

Para entrenar las políticas neuronales por separado y guardar sus pesos:

```powershell
python train_policies.py --output checkpoints --epochs 10
python main.py --neural --steps 100
```

Para ejecutar una política neuronal guardada:

```powershell
python main.py --policy-file experiments\stage2\checkpoints\seed-4\best.json --steps 100
python main.py --load best --steps 100
python main.py --resume --steps 100
```

`--load best` utiliza `checkpoints/best.json` y desactiva la exploración.
`--resume` carga `checkpoints/latest.json`. También se puede ejecutar una
política guardada en modo visual:

```powershell
python main.py --visual --policy-file experiments\stage2\checkpoints\seed-4\best.json --steps 100
```

Para cumplir el protocolo mínimo de evaluación, entrena tres semillas:

```powershell
python train_policies.py --output checkpoints --epochs 10 --seeds 1 2 3
python benchmark.py --checkpoints checkpoints --seeds 1 2 3
python plot_results.py --results checkpoints --output results
```

El benchmark compara la política aleatoria, la heurística y REINFORCE. El
resultado se presenta como media +/- desviación estándar entre semillas.
Cada semilla guarda sus recompensas, longitudes y pérdidas en
`checkpoints/seed-N/training_results.json`. `plot_results.py` lee esos datos,
calcula la media y la desviación estándar por episodio para recompensa,
longitud y éxito, y genera
`results/learning_curves.png`.

El entrenamiento utiliza REINFORCE: cada episodio muestrea acciones de la
política, calcula recompensas y actualiza la red usando los retornos
descontados. No utiliza las acciones de `RuleBasedPolicy` como etiquetas.

## Protocolo experimental de la Etapa 2

Para regenerar el experimento principal con las cinco semillas requeridas:

```powershell
python run_experiments.py --output experiments\stage2 --epochs 10 --episodes 50 --steps-per-episode 50 --evaluation-episodes 10 --seeds 1 2 3 4 5
```

Este comando genera las métricas, checkpoints y gráficas del protocolo
principal en `experiments/stage2/`.

Para ejecutar el módulo adicional de sensibilidad de la tasa de aprendizaje
para un equipo de tres integrantes:

```powershell
python run_sensitivity.py --output experiments\sensitivity --learning-rates 0.005 0.01 0.02 --epochs 10 --episodes 50 --steps-per-episode 50 --evaluation-episodes 10 --seeds 1 2 3
```

El estudio genera un subdirectorio por tasa, `sensitivity_summary.csv`,
`sensitivity_comparison.png` y los metadatos del protocolo en
`experiments/sensitivity/`.

## Documentacion metodologica de la Etapa 2

La formulacion del MDP, la justificacion de los perfiles de animales, las
fuentes de datos de referencia, el protocolo experimental, el entrenamiento y
la evaluacion se documentan en `ETAPA2_DOCUMENTACION.md`.

Este manual se limita a explicar la ejecucion del sistema. Los archivos de
referencia disponibles para la parametrizacion de aves son:

- `Documentos/Birds Global Avian Species Morphological and Ecological Traits.csv`;
- `Documentos/AVONET Supplementary dataset 1.xlsx`.

Estos archivos se consideran fuentes de referencia para adaptar rasgos
biologicos a los perfiles abstractos del simulador. La ejecucion actual no
lee directamente esos archivos al iniciar `main.py`; las variaciones usadas
por el mundo se configuran mediante `Variation` y sus reglas de simulacion.
La explicacion de esta adaptacion y sus limitaciones se encuentra en la
seccion correspondiente de `ETAPA2_DOCUMENTACION.md`.

## Configuracion de la Fase 1

Los valores se encuentran en `SimulationConfig` dentro de `config.py`. Se pueden modificar al crear una configuracion para experimentar sin cambiar las reglas del mundo:

| Parametro | Funcion |
| --- | --- |
| `width`, `height` | Dimensiones del mapa. |
| `initial_herbivores`, `initial_carnivores` | Poblaciones iniciales. |
| `initial_food` | Cantidad inicial de comida. |
| `food_regrowth_rate` | Probabilidad de regeneracion de comida. |
| `initial_energy`, `max_energy` | Energia inicial y limite de referencia. |
| `movement_cost`, `hunger_cost` | Costes energeticos por accion. |
| `max_age` | Edad a partir de la cual muere un animal. |
| `perception_radius` | Distancia maxima para percibir objetivos. |
| `seed` | Semilla para reproducir una simulacion. |

La configuracion rechaza dimensiones no positivas, cantidades negativas, tasas fuera de `0.0` a `1.0` y costes energeticos negativos.

## Estructura

- `config.py`: parametros configurables del mundo.
- `environment/`: mapa, recursos y ciclo de simulacion.
- `agents/`: estado individual y acciones.
- `policies/`: decisiones individuales basadas en reglas o redes.
- `supervisors/`: contrato y objetivos colectivos. Los supervisores son opcionales.
- `metrics/`: resumen serializable del estado del mundo.
- `visualization/`: ventana 2D con matplotlib, independiente de la logica del mundo.
- `learning/`: observaciones, recompensas y prototipos de entrenamiento.
- `tests/`: pruebas de las fases implementadas y de los contratos de extension.

## Contratos de extension

`World` acepta un diccionario opcional de supervisores por especie. En cada paso consulta una vez a cada supervisor activo y guarda el `Objective` elegido en los animales de esa especie. Las políticas actuales consultan el objetivo mediante `animal.objective`: el supervisor puede
priorizar supervivencia, búsqueda de alimento, caza o reproducción antes de que la política
individual tome su decisión.

La politica individual sigue usando `choose_action(animal, world)`, por lo que las politicas basadas en reglas y las neuronales existentes mantienen compatibilidad.
