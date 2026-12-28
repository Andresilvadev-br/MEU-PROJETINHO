"""Gera game/parts/catalog.json. Edite aqui e rode de novo; o jogo só lê o JSON.
Valores são de simulação do jogo, não receitas de preparação real."""
import json, pathlib
P = []
def part(id, slot, name, desc, brand="Original", price=0, mass=0.0, quality=0.8, life=1.0, level=0,
         set=None, mul=None, add=None, prov=None, req=None, fits=None, sound=None, visual=None, extra=None):
    P.append(dict(id=id, slot=slot, name=name, desc=desc, brand=brand, price=price, mass=mass, quality=quality,
                  life=life, level=level, set=set or {}, mul=mul or {}, add=add or {}, provides=prov or {},
                  requires=req or [], fits=fits or {}, sound=sound or {}, visual=visual or {}, boost_extra=extra or []))
def need(slot, key, op, value, level, msg): return dict(slot=slot, key=key, op=op, value=value, level=level, msg=msg)
ENG = {"engine_family": ["w3_10t"]}; BOX = {"gearbox_family": ["at6_250"]}; HUB = {"bolt": ["5x100"]}
B, W = "bloqueia", "alerta"
# ---------------- ECU
part("ecu_stock","ecu","Mapa original","Calibração de fábrica, com folga contra detonação.",quality=.95,prov={"level":0},fits=ENG)
part("ecu_s1","ecu","Remap Stage 1","Mais pressão em médio giro e pedal mais direto.","Trovão ECU",1900,0,.88,1,1,set={"engine.knock_margin":.92,"engine.cut_rpm":6600},mul={"engine.throttle_response":1.25},prov={"level":1},fits=ENG,extra=[[1500,.03],[2200,.26],[3500,.32],[5500,.40],[6500,.22]],
     req=[need("spark_plugs","heat","<=",7,W,"Velas gastas ou quentes demais aumentam falhas neste mapa.")])
part("ecu_s2","ecu","Remap Stage 2","Usa a folga de fluxo do downpipe e do intercooler.","Trovão ECU",2900,0,.86,1,2,set={"engine.knock_margin":.97,"engine.cut_rpm":6700},mul={"engine.throttle_response":1.4},prov={"level":2},fits=ENG,extra=[[1500,.04],[2300,.38],[3500,.50],[5500,.66],[6500,.42]],sound={"pops":.5},
     req=[need("downpipe","flow",">=",1.3,W,"Sem downpipe livre a turbina trabalha acima do previsto."),need("intercooler","cap",">=",1.2,W,"O intercooler original vai saturar de calor.")])
part("ecu_s3","ecu","Mapa Stage 3","Calibração para turbina maior e alimentação ampliada.","Trovão ECU",4800,0,.84,1,3,set={"engine.knock_margin":1.0,"engine.cut_rpm":7100,"engine.redline_rpm":6800,"engine.lambda_wot":.87},mul={"engine.throttle_response":1.5},prov={"level":3},fits=ENG,extra=[[2000,.05],[2800,.45],[3500,.85],[4500,1.15],[5500,1.40],[6500,1.35],[7200,1.0]],sound={"pops":.9},
     req=[need("turbo","level",">=",2,B,"O mapa Stage 3 exige turbina híbrida ou maior."),need("injectors","flow",">=",18,B,"Vazão de injetores insuficiente para este mapa."),need("fuel_pump","flow",">=",18,B,"Bomba de combustível insuficiente para este mapa."),need("rods","torque",">=",300,W,"As bielas originais não foram feitas para este torque.")])
part("ecu_custom","ecu","ECU programável","Pressão, mistura e limite ajustáveis na oficina.","Trovão ECU",6900,.4,.9,1,3,set={"engine.knock_margin":.95},mul={"engine.throttle_response":1.4},prov={"level":3,"custom":1},fits=ENG)
# ---------------- turbo
part("turbo_stock","turbo","Turbina original","Rotor pequeno, resposta rápida.",mass=0,prov={"level":0,"flange":"T-W3"},fits=ENG)
part("turbo_hybrid","turbo","Turbina híbrida","Carcaça original com rotor maior.","Ventania",5200,.6,.86,.9,2,set={"engine.compressor_radius":.0230,"engine.choke_flow":.178,"engine.opt_flow":.082,"engine.turbo_inertia":2.0e-5,"engine.turbine_k":1.05e-5,"ratings.turbo_speed":22500},mul={"engine.eta_c":1.02},prov={"level":2,"flange":"T-W3"},fits=ENG,sound={"spool":1.7,"spool_pitch":.92})
part("turbo_big","turbo","Turbina Stage 3","Mais fôlego em alta, com mais lag.","Ventania",8900,1.9,.88,.9,3,set={"engine.compressor_radius":.0262,"engine.choke_flow":.225,"engine.opt_flow":.108,"engine.turbo_inertia":3.3e-5,"engine.turbine_k":1.35e-5,"ratings.turbo_speed":20500},mul={"engine.eta_c":1.04,"engine.eta_t":1.03},prov={"level":3,"flange":"T-W3"},fits=ENG,sound={"spool":2.1,"spool_pitch":.80},
     req=[need("downpipe","flow",">=",1.3,B,"A saída desta turbina não encaixa no downpipe original."),need("clutch","torque",">=",330,W,"A embreagem de bloqueio original deve patinar.")])
# ---------------- intercooler / radiador
part("bov_stock","relief","Válvula recirculada","Devolve o ar para a admissão, quase sem barulho.",quality=.85,fits=ENG)
part("bov_open","relief","Válvula aberta para o ar","Solta a pressão para fora quando você tira o pé: dá aquele sopro alto. Não aumenta a potência.","Ventania",890,.2,.85,1.0,1,fits=ENG,sound={"alivio":.2})
part("ic_stock","intercooler","Intercooler original","Integrado ao coletor de admissão.",prov={"cap":1.0},fits=ENG)
part("ic_sport","intercooler","Intercooler frontal","Colmeia maior, demora a saturar.","Geada",2400,3.2,.85,1,2,set={"engine.ic_eff":.84,"engine.ic_heat":10.0},mul={"engine.ic_restriction":.85},prov={"cap":1.5},fits=ENG,visual={"intercooler":"front"})
part("ic_race","intercooler","Intercooler de competição","Volume alto e baixa restrição.","Geada",4300,5.4,.9,1,3,set={"engine.ic_eff":.90,"engine.ic_heat":15.0},mul={"engine.ic_restriction":.7,"engine.manifold_volume":1.35},prov={"cap":2.2},fits=ENG,visual={"intercooler":"front_big"})
part("rad_stock","radiator","Radiador original","",prov={"cap":1.0},fits=ENG)
part("rad_sport","radiator","Radiador de alumínio","Mais troca de calor para uso forte.","Geada",1700,1.1,.88,1,2,mul={"engine.cooling_gain":1.35,"engine.oil_ua":1.15},prov={"cap":1.35},fits=ENG)
part("rad_race","radiator","Radiador duplo + óleo","Radiador de alumínio com trocador de óleo externo.","Geada",3600,4.0,.92,1,3,mul={"engine.cooling_gain":1.7,"engine.oil_ua":1.6},prov={"cap":1.7},fits=ENG)
# ---------------- admissão
part("intake_stock","intake","Admissão original","Caixa ressonadora fechada.",prov={"flow":1.0},fits=ENG)
part("intake_cold","intake","Admissão fria","Duto direto, som de sucção presente.","Ventania",1450,-.6,.84,1,1,mul={"engine.intake_restriction":.55},prov={"flow":1.5},fits=ENG,sound={"intake":1.9,"caixa":.2},visual={"intake":"cold"})
part("filter_stock","air_filter","Filtro de papel","",life=.6,prov={"flow":1.0},fits=ENG)
part("filter_sport","air_filter","Filtro lavável","Menos restrição.","Ventania",320,-.1,.82,.8,1,mul={"engine.intake_restriction":.82},prov={"flow":1.25},fits=ENG,sound={"intake":1.2,"filtro":1.2})
# ---------------- escape
part("dp_stock","downpipe","Downpipe original","Com catalisador de fábrica.",prov={"flow":1.0},fits=ENG)
part("dp_sport","downpipe","Downpipe esportivo","Catalisador de alto fluxo.","Aço Bravo",2100,-1.4,.86,1,2,mul={"engine.exhaust_restriction":.58,"engine.turbine_k":1.03},prov={"flow":1.5},fits=ENG,sound={"exhaust":1.35,"bright":1.2,"pops":.25,"cat":.45,"dp":1.12})
part("dp_race","downpipe","Downpipe de pista","Passagem livre, uso em circuito fechado.","Aço Bravo",2600,-3.0,.86,1,3,mul={"engine.exhaust_restriction":.42,"engine.turbine_k":1.05},prov={"flow":2.0},fits=ENG,sound={"exhaust":1.7,"bright":1.45,"pops":.5,"cat":.05,"dp":1.22})
part("exhaust_stock","exhaust","Escapamento original","",prov={"dia":50},fits=ENG)
part("exhaust_sport","exhaust","Escapamento 2,5\"","Aço inox com curvas suaves.","Aço Bravo",2300,-2.5,.87,1,2,mul={"engine.exhaust_restriction":.70},prov={"dia":63},fits=ENG,sound={"exhaust":1.35,"pipe":1.12,"reson":.6},visual={"exhaust":"dual"})
part("exhaust_race","exhaust","Escapamento 3\" titânio","Mínima contrapressão.","Aço Bravo",7200,-7.0,.92,1,3,mul={"engine.exhaust_restriction":.52},prov={"dia":76},fits=ENG,sound={"exhaust":1.6,"pipe":1.2,"bright":1.2,"reson":0.0},visual={"exhaust":"quad"})
part("muffler_stock","muffler","Abafador original","",prov={"damp":1.0},fits=ENG)
part("muffler_sport","muffler","Abafador esportivo","Grave encorpado sem exagero.","Aço Bravo",890,-1.5,.85,.9,1,mul={"engine.exhaust_restriction":.90},prov={"damp":.6},fits=ENG,sound={"muffle":.58})
part("muffler_open","muffler","Ponteira direta","Praticamente sem abafamento.","Aço Bravo",450,-4.0,.7,.9,2,mul={"engine.exhaust_restriction":.80},prov={"damp":.2},fits=ENG,sound={"muffle":.18,"pops":.3})
# ---------------- alimentação e ignição
part("inj_stock","injectors","Injetores originais","",prov={"flow":16.0},fits=ENG)
part("inj_sport","injectors","Injetores +35%","","Jato",2600,0,.88,.95,2,set={"engine.injector_g_s":19.8},prov={"flow":19.8},fits=ENG)
part("inj_race","injectors","Injetores +80%","","Jato",4700,0,.9,.95,3,set={"engine.injector_g_s":26.5},prov={"flow":26.5},fits=ENG,req=[need("fuel_pump","flow",">=",18,W,"A bomba original não acompanha estes injetores.")])
part("pump_stock","fuel_pump","Bomba original","",prov={"flow":15.6},fits=ENG)
part("pump_sport","fuel_pump","Bomba de alta reforçada","","Jato",3100,.3,.88,.95,2,set={"engine.pump_g_s":20.5},prov={"flow":20.5},fits=ENG)
part("pump_race","fuel_pump","Bomba dupla","","Jato",5200,1.2,.9,.95,3,set={"engine.pump_g_s":28.0},prov={"flow":28.0},fits=ENG)
part("plugs_stock","spark_plugs","Velas originais","",life=.5,prov={"heat":6},fits=ENG)
part("plugs_cold","spark_plugs","Velas frias de irídio","Resistem a mais pressão e temperatura.","Centelha",420,0,.92,.8,1,mul={"ratings.ignition_pressure":1.45},prov={"heat":7},fits=ENG)
part("battery_stock","battery","Bateria 60 Ah","",life=.7,prov={"ah":60})
part("battery_agm","battery","Bateria AGM 70 Ah","","Centelha",1150,1.5,.93,1,1,mul={"engine.starter_power":1.12},prov={"ah":70})
# ---------------- internos
part("pistons_stock","pistons","Pistões originais","Alumínio fundido.",prov={"pressure":118},fits=ENG)
part("pistons_forged","pistons","Pistões forjados","Suportam mais pressão; taxa um pouco menor.","Forja Sul",5400,.12,.93,1.3,3,set={"ratings.peak_pressure":190,"engine.compression_ratio":9.8},mul={"engine.friction_gain":1.03},prov={"pressure":190},fits=ENG,sound={"folga":1.35})
part("rods_stock","rods","Bielas originais","",prov={"torque":265},fits=ENG)
part("rods_forged","rods","Bielas forjadas","","Forja Sul",3900,.2,.93,1.3,3,set={"ratings.rod_torque":440,"ratings.rod_rpm":8200},prov={"torque":440},fits=ENG)
# ---------------- transmissão
part("clutch_stock","clutch","Bloqueio do conversor original","",prov={"torque":270},fits=BOX)
part("clutch_sport","clutch","Bloqueio reforçado","Discos de fricção com mais capacidade.","Tração Total",3300,.5,.88,1,2,set={"converter.lockup_capacity_nm":390},prov={"torque":390},fits=BOX)
part("trans_stock","transmission","Câmbio AT6 original","",prov={"torque":250},fits=BOX)
part("trans_sport","transmission","AT6 reforçado","Trocas mais rápidas e mais capacidade.","Tração Total",7800,2.0,.9,1.1,3,set={"gearbox.shift_time_s":.16,"ratings.trans_torque":400},mul={"gearbox.drag_nm":1.1},prov={"torque":400},fits=BOX)
part("diff_stock","differential","Diferencial aberto","",prov={"torque":300},fits=BOX)
part("diff_lsd","differential","Diferencial autoblocante","Põe potência no chão na saída de curva.","Tração Total",6200,1.4,.9,1,3,set={"differential.type":"lsd","differential.preload_nm":60,"differential.lock_accel":.42},prov={"torque":480},fits=BOX)
# ---------------- chassi
part("susp_stock","suspension","Suspensão original","",prov={"drop":0})
part("susp_sport","suspension","Kit esportivo -30 mm","Molas e amortecedores mais firmes.","Chão Firme",3400,-1.0,.87,1,1,mul={"susp_front.spring_n_m":1.35,"susp_rear.spring_n_m":1.35,"susp_front.damper_bump":1.4,"susp_front.damper_rebound":1.4,"susp_rear.damper_bump":1.4,"susp_rear.damper_rebound":1.4},add={"chassis.cg_h":-.03,"chassis.ride_drop":.03},prov={"drop":30})
part("susp_coil","suspension","Coilover regulável","Altura e carga ajustáveis.","Chão Firme",7900,-2.5,.93,1,2,mul={"susp_front.spring_n_m":1.8,"susp_rear.spring_n_m":1.8,"susp_front.arb_n_m":1.3,"susp_rear.arb_n_m":1.5,"susp_front.damper_bump":1.8,"susp_front.damper_rebound":1.8,"susp_rear.damper_bump":1.8,"susp_rear.damper_rebound":1.8},add={"chassis.cg_h":-.045,"chassis.ride_drop":.045},prov={"drop":45,"adjustable":1})
part("brakes_stock","brakes","Freios originais","Disco ventilado 276 mm e sólido 230 mm.",prov={"min_rim":15})
part("brakes_sport","brakes","Discos 312 mm","Pinças maiores e pastilhas de alto atrito.","Mordida",4600,3.4,.9,1,2,mul={"brakes.front_torque_max":1.28,"brakes.rear_torque_max":1.12,"brakes.heat_kj_k_front":1.4},add={"brakes.fade_c":90},prov={"min_rim":17},req=[need("wheels","rim",">=",17,B,"Discos de 312 mm não cabem em rodas menores que 17\".")],visual={"brakes":"sport"})
part("brakes_race","brakes","Kit 345 mm de 6 pistões","Resistência a fadiga para uso contínuo.","Mordida",11800,2.0,.95,1.1,3,mul={"brakes.front_torque_max":1.5,"brakes.rear_torque_max":1.2,"brakes.heat_kj_k_front":1.9},add={"brakes.fade_c":180},prov={"min_rim":18},req=[need("wheels","rim",">=",18,B,"Discos de 345 mm exigem rodas de 18\" ou mais.")],visual={"brakes":"race"})
# ---------------- peso e ar por baixo: nada aqui aparece por fora, por isso não pede peça 3D
part("weight_stock","weight","Acabamento completo","Isolamento, estepe e ferramentas de fábrica.",quality=.95)
part("weight_light","weight","Alívio de peso","Sem estepe, ferramentas e parte do isolamento. O motor se ouve mais por dentro.","Pena",900,-38,.9,1,1,add={"chassis.cg_h":.004},sound={"forro":.8})
part("weight_race","weight","Alívio de pista","Sem isolamento nem forros do assoalho e com vidros traseiros finos.","Pena",3800,-86,.9,1,2,add={"chassis.cg_h":.010},sound={"forro":.5})
part("aero_stock","aero","Assoalho original","",quality=.95)
part("aero_flat","aero","Assoalho liso","Placas embaixo do carro: menos arrasto na estrada.","Vento Leste",1900,4.5,.9,1,1,mul={"chassis.cd":.945},add={"handling.cl_f":-.03,"handling.cl_r":-.03})
part("aero_track","aero","Assoalho com difusor","Puxa o carro para o chão em alta. Segura mais nas curvas rápidas e perde um pouco de velocidade final.","Vento Leste",6200,9.0,.9,1,3,mul={"chassis.cd":1.03},add={"handling.cl_f":-.16,"handling.cl_r":-.19})
# rodas e pneus: uma pasta por modelo em game/parts/wheels e game/parts/tires (ver docs/PECAS.md)
stock = None
stages = {
 "stock":{"name":"Original","parts":{}},
 "stage1":{"name":"Stage 1","parts":{"ecu":"ecu_s1","air_filter":"filter_sport","spark_plugs":"plugs_cold"}},
 "stage2":{"name":"Stage 2","parts":{"ecu":"ecu_s2","air_filter":"filter_sport","spark_plugs":"plugs_cold","intake":"intake_cold","intercooler":"ic_sport","downpipe":"dp_sport","exhaust":"exhaust_sport","muffler":"muffler_sport","clutch":"clutch_sport","radiator":"rad_sport"}},
 "stage3":{"name":"Stage 3","parts":{"ecu":"ecu_s3","air_filter":"filter_sport","spark_plugs":"plugs_cold","intake":"intake_cold","intercooler":"ic_race","downpipe":"dp_race","exhaust":"exhaust_race","muffler":"muffler_sport","clutch":"clutch_sport","radiator":"rad_race","turbo":"turbo_big","injectors":"inj_race","fuel_pump":"pump_race","pistons":"pistons_forged","rods":"rods_forged","transmission":"trans_sport","differential":"diff_lsd","suspension":"susp_coil","brakes":"brakes_sport","wheels":"wheels_18","tires":"tires_215_45_18"}},
}
slots = {k:v for k,v in [("ecu","ECU"),("turbo","Turbina"),("relief","Válvula de alívio"),("intercooler","Intercooler"),("radiator","Radiador"),("intake","Admissão"),("air_filter","Filtro de ar"),("downpipe","Downpipe"),("exhaust","Escapamento"),("muffler","Abafador"),("injectors","Injetores"),("fuel_pump","Bomba de combustível"),("spark_plugs","Velas"),("pistons","Pistões"),("rods","Bielas"),("clutch","Embreagem"),("transmission","Transmissão"),("differential","Diferencial"),("suspension","Suspensão"),("brakes","Freios"),("weight","Peso"),("aero","Aerodinâmica"),("wheels","Rodas"),("tires","Pneus"),("battery","Bateria")]}
out = pathlib.Path(__file__).parents[1]/"game/parts/catalog.json"
ids=[p["id"] for p in P]; assert len(ids)==len(set(ids)); assert all(p["slot"] in slots for p in P)
for s in stages.values(): assert all(v in ids for k,v in s["parts"].items() if k not in ("wheels","tires"))
out.write_text(json.dumps(dict(schema="projetinho.parts/1",slots=slots,stages=stages,parts=P),ensure_ascii=False,indent=1),encoding="utf8")
print(len(P),"peças em",len(slots),"posições")
