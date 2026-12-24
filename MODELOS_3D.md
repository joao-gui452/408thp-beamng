# Peugeot 408 THP brasileiro 2017 (facelift): modelo 3D

Carroceria e interior refeitos do zero em dezembro de 2026, por superfícies calculadas em
Python e montadas no Blender 4.5. As proporções foram traçadas sobre o blueprint e as fotos
oficiais. **Nenhuma foto do carro é usada como textura**: todas as texturas são geradas em
`tools/p408_src/texturas.py`. Não é CAD de fábrica nem escaneamento.

## Arquivos

- `modelos_3d/Peugeot_408_THP_2017.blend`: cena editável (a de 2016 é a versão antiga).
- `vehicles/vivace/p408/p408.dae`: 70 malhas, cerca de 1 milhão de triângulos.
- `vehicles/vivace/p408/quadro_408.html`: quadro de instrumentos, computador de bordo e visor central, ao vivo.
- `vehicles/vivace/p408/p408.materials.json` e `p408_exterior.jbeam`: **gerados**, não edite à mão.
- `previews/*.png`: capturas feitas dentro do jogo.
- `dist/peugeot_408_thp_3d_experimental.zip`: pacote do mod.

## No jogo

Seletor de veículos → **Cherrier Vivace** → uma destas configurações:

| Configuração | O que é |
|---|---|
| `p408_2016_griffe_AT6` | 408 Griffe THP 2017, automático |
| `p408_2016_MT6` | 408 THP 2017, manual |
| `p408_2016_griffe_AT6_5pessoas` | Griffe com 5 ocupantes |

**Peso no carro:** Ctrl+W → Peças → *Carga: pessoas no carro*: 1, 2 ou 5 pessoas, ou 5 pessoas com
bagagem. Em *Ajustes* dá para mudar o peso por pessoa (40 a 130 kg, padrão 75) e a bagagem.

**Quadro:** fundo branco com luz azulada e informações em vermelho. Acende com a ignição; com os faróis ligados fica mais fraco e mais azul. As luzes (farol, seta,
injeção, freio de mão, óleo, bateria, ESP, combustível), a marcha, a autonomia, o consumo médio,
a velocidade, o hodômetro, a hora e a data são dados reais do jogo. O consumo só aparece
depois de uns 500 m rodados.

**Lanterna traseira:** guia de luz em "C" na peça da lateral e contorno aceso na tampa; o freio
aumenta o brilho e a seta acende nas células de baixo.

## Coordenadas

Metros; frente **−Y**, altura **+Z**, esquerda **+X**. Rodas em Y −1,342 e +1,338 (as do Vivace:
os pontos de fixação da suspensão não mudaram). O volante fica 41 mm acima do volante do Vivace, para o quadro
aparecer inteiro na câmera do motorista.

## Limites

- Colisão e deformação continuam as do Vivace hatch: a ponta do porta-malas passa dos nodes
  traseiros e a tampa abre pela articulação do hatch.
- Pneu físico 215/45 R17, como na roda original do mod.
- Não foram testadas batidas. Não há LOD, e o DAE tem 193 MB.
- Os espelhos usam material refletivo simples.

## Gerar de novo

```powershell
$b='C:\Program Files\Blender Foundation\Blender 4.5'; $py="$b\4.5\python\bin\python.exe"
& $py tools\p408_src\panels.py C:\tmp\p408_pan
& "$b\blender.exe" -b --factory-startup --python tools\build_p408.py -- C:\tmp\p408_pan --save modelos_3d\Peugeot_408_THP_2017.blend
& $py tools\integrate_p408.py
& $py tools\validate_p408.py
& "$b\blender.exe" -b modelos_3d\Peugeot_408_THP_2017.blend --python tools\p408_src\fuga.py   # frestas: perto de 0 por assento
& $py tools\package_p408.py
```

| Arquivo em `tools/p408_src` | Conteúdo |
|---|---|
| `surface.py` | forma da carroceria |
| `panels.py` | recorte das peças, vidros, lanternas e forros das portas |
| `interior.py` | painel, volante, console, bancos |
| `quadro_408.html` | mostradores e telas (o `integrate` copia para o veículo) |
| `fuga.py` | mede frestas: lança raios de cada assento e conta os que saem sem passar por vidro |
| `texturas.py`, `compactar.py` | texturas próprias; redução do DAE |

## Referências (só para olhar)

- [Peugeot, press kit do 408, 2016](https://www.media.stellantis.com/br-pt/peugeot/press/press-kit-salao-do-automovel-2016-408)
- [car.blog.br, fotos do 408 2016](https://www.car.blog.br/2015/11/novo-peugeot-408-2016-fotos-precos-e.html)
- [BeamNG, modelagem de veículos](https://docs.beamng.com/modding/vehicle/vehicle_modeling/)

Peugeot e seus emblemas pertencem aos titulares. Projeto independente, sem afiliação.
