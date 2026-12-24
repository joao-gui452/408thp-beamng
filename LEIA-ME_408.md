# Pré-mod Peugeot 408 THP (BeamNG 0.39)

> **Atualização — modelos 3D:** o projeto agora inclui uma carroceria aproximada do 408
> brasileiro 2016–2019, arquivo Blender, DAE, materiais e duas configurações experimentais.
> Veja [MODELOS_3D.md](MODELOS_3D.md) para abrir os arquivos, instalar e conhecer os limites.
> O guia abaixo documenta a base mecânica original; os trechos sobre criar o primeiro 3D
> foram mantidos como referência do planejamento inicial.

Base pra você ir montando o 408 THP. Ele é feito **em cima do Cherrier Vivace**, que no
BeamNG é o "primo" do 308/408 (mesmo porte, motor transversal, McPherson na frente e eixo de
torção atrás). Assim o carro já roda, bate, deforma e tem som desde o primeiro minuto. Você só
vai ajustando os números.

> Por que não é um carro separado? O jogo só carrega peças da pasta do próprio carro e da pasta
> `common`. Pra ter um "Peugeot 408" separado na lista de carros é preciso um modelo 3D próprio
> (arquivo `.dae`). Veja a parte **Próximos passos** no final deste guia.

---

## Como abrir no jogo

1. Abra o BeamNG. O mod já está em `mods/unpacked/peugeot_408_thp` e é carregado sozinho.
2. Na lista de veículos: **Cherrier Vivace** → escolha a configuração
   - **Peugeot 408 Griffe THP (AT6)**, com câmbio automático de 6 marchas
   - **Peugeot 408 THP (Manual 6M)**
3. Menus úteis:
   - **Ctrl+W**: menu de peças. Dá pra trocar a ECU (165 cv, 173 cv ou Stage 1), o câmbio, o turbo etc.
   - Aba **Tuning** do mesmo menu: relações de marcha, diferencial, molas, altura e amortecedores. Os itens do mod começam com "408 -".
   - **Ctrl+R**: recarrega o carro. Sempre que editar um arquivo `.jbeam`, salve e aperte Ctrl+R.
   - **~** (console): mostra erros se algum arquivo estiver com problema.

---

## Arquivos

```
peugeot_408_thp/
├─ LEIA-ME_408.md                    ← este guia
└─ vehicles/vivace/
   ├─ p408_thp_griffe_AT6.pc         ← configuração AUTOMÁTICA (lista de peças + valores de tuning)
   ├─ info_p408_thp_griffe_AT6.json  ← nome e descrição que aparecem na lista
   ├─ p408_thp_MT6.pc                ← configuração MANUAL
   ├─ info_p408_thp_MT6.json
   └─ p408/
      ├─ p408_engine_thp.jbeam       ← motor 1.6 THP + 3 ECUs
      ├─ p408_transmission.jbeam     ← câmbio AT6 Aisin, manual 6M e diferencial
      └─ p408_suspension.jbeam       ← molas e amortecedores ajustáveis
```

Todas as peças do mod começam com `p408_`, então não brigam com as peças do Vivace nem com
outros mods.

---

## Onde mexer

| Quero mudar...               | Arquivo                    | Onde                                                        |
|------------------------------|----------------------------|-------------------------------------------------------------|
| Curva de torque (aspirado)   | `p408_engine_thp.jbeam`    | `"torque"` dentro de `mainEngine`                           |
| Pressão do turbo (boost)     | `p408_engine_thp.jbeam`    | `"wastegateStart"` em cada ECU (psi: [1ª marcha, resto])    |
| Formato da curva do turbo    | `p408_engine_thp.jbeam`    | `"engineDef"` em cada ECU                                   |
| Corte de giro                | `p408_engine_thp.jbeam`    | `"revLimiterRPM"` em cada ECU                               |
| Som do motor                 | `p408_engine_thp.jbeam`    | `soundConfig` / `soundConfigExhaust`                        |
| Relações de marcha           | menu Tuning, ou `p408_transmission.jbeam` | `"variables"` (valor default)                 |
| Velocidade das trocas (AT)   | `p408_transmission.jbeam`  | `"gearChangeTime"`, `lowShiftUpRPM`, `torqueConverter...`   |
| Diferencial                  | menu Tuning, ou o `.pc`    | `"$p408_finaldrive"` em `"vars"`                            |
| Molas, altura, amortecedores | menu Tuning                | variáveis `$p408_spring_*`, `$p408_height_*`, `$p408_damp_*` |
| Rodas, pneus, freios, cor    | menu de peças (Ctrl+W), depois salve a config | ou edite o `.pc` direto              |

### Como o torque do turbo é calculado

```
torque final ≈ torque_aspirado × (1 + 0,0000087 × boost_Pa × eficiência)  − atritos
boost_Pa = psi × 6895          (16 psi ≈ 1,1 bar)
```

Então:
- quer mais torque **em baixa**: aumente a eficiência nas linhas de 1500 a 2500 rpm do `engineDef`;
- quer mais torque **em tudo**: aumente o `wastegateStart`;
- quer mais **cv no alto**: aumente a eficiência de 5000 a 6500 rpm.

Valores calculados das ECUs incluídas:

| ECU                     | Boost   | Torque máx.                  | Potência máx.     |
|-------------------------|---------|------------------------------|-------------------|
| THP 165 cv (Gasolina)   | 16 psi  | 240 Nm (24,5 kgfm) 1500–4000 | ~165 cv @ 6000    |
| THP 173 cv (Etanol)     | 16 psi  | 240 Nm (24,5 kgfm)           | ~173 cv @ 6000    |
| THP Stage 1             | 21 psi  | 290 Nm (29,6 kgfm)           | ~203 cv @ 5500    |

> O BeamNG não simula etanol. A ECU "Etanol" é só um mapa com mais potência no alto.
> Na 1ª marcha o boost é limitado (13–16 psi) pra não patinar tanto; tire isso trocando
> `[13.0, 16.0]` por `16.0`.

Pra conferir no jogo, adicione o app **Torque Curve** na tela (menu UI Apps).

---

## O que é real e o que é aproximado

| Item                               | Situação                                                  |
|------------------------------------|-----------------------------------------------------------|
| 165/173 cv, 24,5 kgfm              | ficha do 408 THP flex                                     |
| Relações do AT6 (Aisin)            | 4,044 / 2,371 / 1,556 / 1,159 / 0,852 / 0,672 / R 3,193  |
| Diferencial do AT6 (3,33)          | **aproximado**, confira e ajuste                          |
| Câmbio manual 6M e diferencial 4,06 | **aproximado** (THP manuais da PSA)                      |
| Suspensão                          | geometria do Vivace; molas, amortecedores e batentes próprios |
| Peso                               | o do Vivace (~1.490 kg); o 408 THP real tem ~1.400–1.430 kg |
| Pneus                              | 215/45 R17 (o Griffe usa 225/45 R17, que não existe na roda 17x7) |

---

## Carroceria sedã (opcional)

Você tem o mod **Cherrier Émoussé** (`vivace_sedan_repo.zip`), que é um Vivace sedã. Ele está
**desativado** e é de 2023, então pode ter bugs no 0.39. Se quiser testar:

1. Ative o mod no Mod Manager.
2. Carregue a config do 408 → Ctrl+W → **Body** → escolha a carroceria sedã.
3. Motor, câmbio e suspensão do 408 continuam funcionando, porque ficam em slots
   separados da carroceria.
4. Se funcionar, salve a config.

---

## 3D do 408 2017 refeito (dezembro de 2026)

Carroceria, rodas, lanternas e interior novos; detalhes em `MODELOS_3D.md`.

- Volante 41 mm mais alto que o do Vivace, com o quadro inteiro visível na câmera do motorista.
- Quadro, computador de bordo e visor central ao vivo (`vehicles/vivace/p408/quadro_408.html`).
- Portas que continuam a linha do painel; lanterna traseira com guia de luz em "C".
- Peça nova de carga: 1, 2 ou 5 pessoas, com ou sem bagagem.

| Teste (smallgrid) | Griffe vazio | Griffe, 5 pessoas | Manual |
|---|---|---|---|
| Parado, 30 s | 0 vigas quebradas | 0 vigas quebradas | 0 vigas quebradas |
| Freada de 80 km/h | 23,2 m | 22,4 m | não medido |

Pendente: colisão traseira própria de sedã, teste de batida e de curva.

---

## Capô, coluna, frestas e câmbio (23/12/2026)

- **Capô:** as bordas da frente e de trás são agora um arco único (`yfrente`, `ycapo` e `ybase` em
  `panels.py`), e o para-choque é cortado pela mesma curva. Antes, cada peça tinha a sua e o vão variava.
- **Base do para-brisa:** grelha preta entre o capô e o vidro, com os limpadores deitados junto ao vidro.
- **Coluna dianteira:** para-brisa mais largo e molduras mais finas.
- **Frestas internas:** a lateral traseira ganhou face interna, e as molduras dos vidros, parede até o forro.
- **Retrovisor e triângulo da porta:** haste larga com base preta; o preto da janela emenda no triângulo.
- **Câmbio automático:** placa cromada mais alta, com o trilho recortado de verdade e fundo escuro separado.

| Raios que escapam para a rua, em 26 mil (`fuga.py`) | Antes de fechar a lateral | Depois |
|---|---|---|
| Motorista | 8 | 2 |
| Passageiro | 8 | 0 |
| Banco traseiro, lado | 69 | 0 |
| Banco traseiro, meio | 21 | 0 |

As quatro portas, o capô e a tampa foram abertos no jogo, sem malha rasgada.

---

## Suspensão com mais curso (24/12/2026)

Com o carro vazio, a mola dianteira já ficava 32 mm comprimida e o batente macio começava aos 30 mm:
o carro andava encostado nele. Os batentes foram afastados, o amortecedor comprime mais fácil e as
molas ficaram um pouco mais firmes, para o carro não arriar com gente dentro.

Depois a carroceria subiu cerca de 36 mm na frente e 21 mm atrás (medido vazio), para igualar o vão
entre pneu e para-lama das fotos do carro real: cerca de 99 mm na frente e 82 mm atrás.

| Medido no smallgrid, a 40 km/h, com 5 pessoas | Antes | Depois |
|---|---|---|
| Pico da frente, lombada de 1,5 m × 8 cm | 79 mm (batente duro em 65) | 79 mm (batente em 103) |
| Pico da traseira, lombada de 3,7 m × 10 cm | 90 mm (batente duro em 80) | 91 mm (batente em 100) |

Compressão contada a partir da posição de projeto. Antes as duas pontas batiam no batente duro; agora
nenhuma encosta, nem com o carro vazio.

| Medido antes de subir a carroceria, sem repetir depois | Vazio | 5 pessoas |
|---|---|---|
| Tranco na frente, lombada de 1,5 m × 8 cm | 1,82 → 1,22 g | 1,82 → 1,37 g |
| Rolagem em círculo a 40 km/h | 2,46 → 2,45° | 2,71 → 2,77° |

- Queda equivalente a 0,25 m com 5 pessoas, também de antes de subir: a frente ficou mais seca (5,5 → 8,2 g).
- O carro puxa de leve para a esquerda com o volante solto: a 60 km/h, vazio, o raio da deriva foi de 3,9 para 6,6 km.
- Para mais curso seria preciso clonar as peças do Vivace: ele tem outro batente fixo em 120 mm.
- O forro das caixas de roda subiu cerca de 5 cm, para o pneu não atravessar no curso máximo.

---

## Quadro de instrumentos branco (24/12/2026)

- Fundo dos quatro mostradores branco, com números e marcas escuros, como no carro real.
- Com a ignição ligada a luz é branca, levemente azulada; com os faróis ligados o azul aparece mais.
- Computador de bordo, hodômetro, luzes-espia, ponteiros e visor central continuam em vermelho.
- As cores ficam em `DIA` e `NOITE`, no começo de `tools/p408_src/quadro_408.html`.

---

## Passageiros e bagagem no lugar (24/12/2026)

- As três cabeças do banco de trás apareciam embaixo do carro, e a do passageiro da frente sumia. A malha da
  cabeça tem um deslocamento próprio de 1,19 m; agora ela é um `prop`, como no ocupante original do jogo.
- Com 2, 5 e 5 pessoas + bagagem, as cabeças continuam no lugar depois de freada, queda, capotagem e reset.
- A bagagem estava amarrada a nós da frente do carro; agora prende no assoalho do porta-malas.

---

## Abrir portas, capô e porta-malas (24/12/2026)

- **Mouse:** clique na maçaneta, por fora ou por dentro. Capô: borda da frente ou embaixo do painel, à esquerda
  do volante. Porta-malas: emblema do leão na tampa. Outro clique fecha.
- **Teclado:** Alt+1 a Alt+4 (portas: dianteira esquerda, dianteira direita, traseira esquerda, traseira direita),
  Alt+5 (capô), Alt+6 (porta-malas), Alt+7 (abrir ou fechar tudo). Exige fechar e abrir o jogo após instalar.
- **Menu radial:** Ações do veículo > Características do veículo > Portas, capô e porta-malas.
- Antes, os pontos de clique estavam nas posições do Vivace, escondidos dentro da malha do 408.
- Arquivos: `vehicles/vivace/lua/controller/p408Aberturas.lua`, `vehicles/vivace/p408/p408.interaction.json`,
  `vehicles/vivace/inputmaps/keyboard_p408.json` e o bloco "portas, capo e porta-malas" do `tools/integrate_p408.py`.

---

## Tampa do porta-malas de sedã (24/12/2026)

- A tampa girava na dobradiça do hatch do Vivace, no teto, e parecia flutuar. A dobradiça agora fica na base do
  vidro traseiro, com batente a 75 graus; abre sozinha e fecha com um clique.
- O tampão traseiro ficou preso à carroceria (antes subia com a tampa) e um pedaço de forro solto no teto foi removido.
- Código: `tampa_seda()` em `tools/integrate_p408.py`; recorte `trunkin` em `tools/p408_src/panels.py`.

---

## Farol refeito (24/12/2026)

- Contorno: ponta de baixo seca e borda interna reta, como no 408 2017.
- Interior: máscara negra com nervuras e filete cromado, dois refletores fundos com frisos, lâmpadas e pisca próprio.
- O farol baixo é o refletor maior, de fora; o alto é o menor, perto da grade.
- Frisos e nervuras são texturas calculadas em `tools/p408_src/texturas.py` (nenhuma foto usada).
- Código: `lamp()` em `tools/build_p408.py`; `head`, `hlA/B/C` e `head_mask1/2` em `tools/p408_src/panels.py`.

---

## Próximos passos (sugestão de roteiro)

1. **Testar e ajustar números**: dirija, compare o 0–100 com a ficha técnica (o real fica
   na faixa de 8–9 s) e ajuste boost, curvas e marchas.
2. **Peso**: pra chegar nos ~1.430 kg dá pra reduzir `nodeWeight` de algumas peças. É um passo
   mais avançado.
3. **Tanque de 60 L**: criar uma peça `p408_fueltank` no slot `vivace_fueltank`.
4. **Visual**: logo, lanternas e grade exigem modelo 3D (Blender → `.dae`) e materiais.
   Com um modelo próprio, este pré-mod vira a base de um carro separado (`vehicles/peugeot_408/`):
   motor, câmbio e suspensão são reaproveitados, trocando o prefixo `vivace_` dos slots.

---

## Colocando o modelo 3D do 408

**A ideia:** a física é o "esqueleto" (nodes e beams, nos `.jbeam`). O 3D é só a "pele" (arquivo
`.dae`) que se deforma junto com os nodes. Cada peça do jbeam diz qual malha usar em
`"flexbodies"`, pelo **nome do objeto no Blender**.

### No Blender
1. Use o **Blender 4.5 LTS**. É com ele que a BeamNG exporta os `.dae` do jogo. Se o seu Blender
   for mais novo e não tiver a opção Collada (.dae), instale o 4.5 LTS só pra importar/exportar.
2. `File → Import → Collada` → `_referencia_blender/vivace.dae` (o Vivace original, só como molde).
3. Alinhe o 408 em cima dele:
   - 1 unidade = 1 metro;
   - Z pra cima e a **frente do carro apontando pra -Y**;
   - roda dianteira do 408 em cima da roda dianteira do Vivace.
4. Separe o 408 em objetos (tecla P → By selection) e dê os nomes da tabela abaixo.
5. Selecione todos os objetos do 408 → `Ctrl+A → All Transforms`. A origem deve ficar em 0,0,0.
6. Nome do **material** no Blender = nome que vai no `p408.materials.json`.
7. Selecione **só** os objetos do 408 e faça `File → Export → Collada`, marcando
   *Selection Only* e *Apply Modifiers*. Salve em `vehicles/vivace/p408/p408.dae`.

| Objeto no Blender        | Substitui a peça do Vivace | Grupo de nodes          |
|--------------------------|----------------------------|-------------------------|
| `p408_body`              | `vivace_body`              | `vivace_body`           |
| `p408_roof`              | `vivace_roof`              | `vivace_body`           |
| `p408_hood`              | `vivace_hood`              | `vivace_hood`           |
| `p408_door_FL/FR/RL/RR`  | `vivace_door_*`            | `vivace_door_*`         |
| `p408_fender_FL/FR`      | `vivace_fender_*`          | `vivace_fender_*`       |
| `p408_bumper_F` / `_R`   | `vivace_bumper_F` / `_R`   | `vivace_bumper_F` / `_R`|
| `p408_trunklid`          | `vivace_tailgate`          | `vivace_tailgate`       |
| `p408_headlight_L/R`     | `vivace_headlight_*`       | `vivace_headlight_*`    |
| `p408_taillight_L/R`     | `vivace_taillight_*`       | `vivace_taillight_*`    |
| `p408_windshield`        | `vivace_glass_F`           | `vivace_windshield`     |
| `p408_mirror_L/R`        | `vivace_mirror_*`          | `vivace_mirror_*`       |

### No jbeam
Cada peça nova é uma cópia da peça do Vivace (mesmos nodes/beams, então bate igual),
trocando só a malha. Exemplo do capô:

```
"p408_hood": {
    "information":{"authors":"...", "name":"408 - Capô"},
    "slotType":"vivace_hood",
    "flexbodies": [
        ["mesh", "[group]:", "nonFlexMaterials"],
        ["p408_hood", ["vivace_hood"]],
    ],
    ... nodes/beams/triangles copiados do vivace_hood ...
},
```

**Limitação:** o 408 tem ~4,69 m e o Vivace hatch ~4,33 m. A parte que "sobra" (porta-malas)
fica sem colisão até mover os nodes pro formato do 408. Esse ajuste é a fase seguinte, e nela
dá pra transformar o mod num carro próprio (`vehicles/peugeot_408/`).

> A pasta `_referencia_blender` é só pra você. Apague antes de publicar o mod.

---

## Deu erro?

- Tela vermelha ou carro sem motor: provavelmente falta uma vírgula ou colchete no `.jbeam`
  que você editou. Abra o console (**~**), que mostra o arquivo e a linha.
- Log completo em `%LOCALAPPDATA%\BeamNG\BeamNG.drive\current\beamng.log`.
- Mudou e nada aconteceu: aperte **Ctrl+R**. Se ainda não funcionar, reinicie o jogo.
