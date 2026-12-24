# Peugeot 408 THP para BeamNG.drive

Peugeot 408 THP brasileiro 2017 (facelift) sobre a base mecânica do Cherrier Vivace, com
carroceria, rodas, lanternas e interior próprios. Feito e testado no BeamNG.drive 0.39.

![Frente do 408 no jogo](previews/frente.png)

| | |
|---|---|
| ![Traseira](previews/traseira.png) | ![Lateral](previews/lateral.png) |
| ![Vista do motorista](previews/motorista.png) | ![Câmbio automático](previews/cambio.png) |

## Instalar

O modelo 3D fica no Git LFS. Instale o [Git LFS](https://git-lfs.com) antes de clonar (o GitHub
Desktop já traz) e clone direto na pasta de mods:

```powershell
git lfs install
git clone https://github.com/joao-gui452/408thp-beamng.git "$env:LOCALAPPDATA\BeamNG\BeamNG.drive\current\mods\unpacked\peugeot_408_thp"
```

O botão *Download ZIP* do GitHub pode trazer só os ponteiros do LFS. Se `p408.dae` tiver menos de
1 KB, rode `git lfs pull` na pasta.

## No jogo

Seletor de veículos → **Cherrier Vivace** → uma das configurações:

| Configuração | Câmbio | Observação |
|---|---|---|
| 408 Griffe THP 2017 | automático, 6 marchas | a principal |
| 408 THP 2017 manual | manual, 6 marchas | |
| 408 Griffe, 5 pessoas | automático, 6 marchas | carregado |

No menu de peças (Ctrl+W) dá para trocar a ECU (165 cv, 173 cv ou Stage 1), a carga (1, 2 ou
5 pessoas, com ou sem bagagem) e ajustar molas, amortecedores, altura e relações de marcha. As
configurações `p408_thp_*` usam a mesma mecânica com a carroceria original do Vivace.

## Suspensão

Ajustada para se comportar como um sedã médio, inclusive cheio: com 5 pessoas, passa numa lombada de
10 cm a 40 km/h sem encostar no batente duro. A altura segue o vão entre pneu e para-lama das fotos do
carro real. Os testes estão em [LEIA-ME_408.md](LEIA-ME_408.md).

## Estrutura

| Pasta | O que tem |
|---|---|
| `vehicles/vivace/` | o que o jogo carrega: configurações, `.jbeam`, malha, materiais e texturas |
| `tools/` | scripts Python que geram a malha, os materiais e o pacote |
| `modelos_3d/` | cena do Blender e relatórios de validação |
| `previews/` | capturas feitas dentro do jogo |
| `LEIA-ME_408.md` | guia da mecânica: onde mexer em motor, câmbio e suspensão, e os testes feitos |
| `MODELOS_3D.md` | guia do modelo 3D: medidas, como gerar de novo, limites |

**Editados à mão:** `p408_engine_thp.jbeam`, `p408_transmission.jbeam` e `p408_suspension.jbeam`.
**Gerados por script** (mude em `tools/` e gere de novo): `p408.dae`, `p408.materials.json`,
`p408_exterior.jbeam`, as texturas e as configurações `p408_2016_*`.

## Limites conhecidos

- A colisão e a deformação ainda são as do Vivace hatch: a ponta do porta-malas não tem colisão
  própria, e a tampa abre pela articulação do hatch.
- Não há versões simplificadas da malha para longe (LOD).
- Batidas ainda não foram testadas.

## Créditos

A base mecânica e parte das peças derivam do Cherrier Vivace, da BeamNG, e só funcionam com o jogo
instalado. As texturas são geradas por script, sem fotos do carro. Peugeot e seus emblemas pertencem
aos titulares. Projeto independente, sem afiliação com a Peugeot ou a BeamNG.
