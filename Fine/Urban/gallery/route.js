/* Practice run. All coordinates are relative to the leading coupler at departure.
   Static scenery only. The actual rail model is repeated separately by the viewer. */
(() => {
'use strict';
// Rasterized wayfinding characters, 20px Noto Sans CJK SC. No fonts or servers at runtime.
const han={"万":"00000000svv7svv70e000e000e000e000uv30uv106g107g107g103g1g3g1o1g1s1o1s0v0c0v00000","胜":"00000080s7t0snt0cmt0cmv7svv7svs0cus0cms0c6s0snv7snv7c6s0c6s0c6s0cuvfmvvf03000000","围":"00000000svv7svv7cg16cvv6cvv6cg16cuf6cuf6cg16cvv6cvv6cgt6cgd6cg16svv7svv7c0060000","广":"00000g300g300030ovv7ovv7o100o100o100o100o100o100o100o000o000s000s000c00080000000","州":"0000000003370337033703378337cff7cfv7cvr7crr74b37g337g337g137o137s037s03700020000","塔":"0000ggh1ohh1otv7otv7ohl1s3f0s3v0opr3ovh7otv7o1v0o100orv3srv3sp030ov30ov30o030000","鱼":"00000e000vf00vf0g360o170svv3svv3ghh3gvv3gvv3ghh3ghh3gvv3gvv10000svv7svv700000000","洞":"00008000svv7ovv70d060cv60sv6sc06sdv6gcv60cp60cp6gfp6gfv6odv6od16sc06scg78cg30000","较":"0000g1c0g1s0s7s0snv7ogv7o263o333cj36sv3esnn703m103u1ofs0sfs0s3u103n70j370j120000","场":"0000g100gpv1gpv1g1s0g1e0s770svv7gpv7g1r6g1r6ghp6grd6ovc6sf67s0774g330op30go10000","口":"000000000000ovv3ovv3o003o003o003o003o003o003o003o003o003o003ovv3ovv3o003o0030000","九":"00000c000c000c000c000c00svv0svv00es00es00es006s006s007s003s4g3sco1ses0s7c0o70000","峰":"0000g160g1u3g1v3slj3stv1slu0s5u1stv7stf7slv3slv3s5c0slv3s7v3snv7suv700c000c00000","山":"00000g100g100g100g10og13og13og13og13og13og13og13og13og13og13ovv3ovv3000300030000","龙":"00000c400cs00co10cg0svv7svv70e700e7306n306n107v103v0g3f0gj76sp76ssv7c8u700000000","泉":"00000g100o10gvv1gvv1gvv1gvv1g1g1gvv1gvv10g13snj3snv10nf0gjv0oht1shp7cu170s000000","阳":"00000000svv7snv7cm17cm17cj17cj17cj17cmv7cmv7cm17sn17sn17cg17cgv7cgv7cg17cg100000","路":"00000060sf60sfu3ccv3csn3svn1svt103s083u1cvn7cv37cjv7c3v3cf33sf33ufv3s0v300330000","浦":"000080e1o1e3gvv70uv700e000e0ssv7stv7gce60sv70sv7gde6gtv7otv7oce6sce7ccu70cm30000","东":"00000o000o100s00svv7svv706000730g330ovv3gvv3003001j003r1g3j3o1j3o137ss360o100000","国":"00000000svv7svv7s007svf7svf7sg17sg17suf7suf7sgd7sgd7svv7svv7s007svv7svv7s0070000","际":"00000000snv3snv3c600c700c300crv7crv7c6c0c6c0cmd3cmd3svd6crc6csc6c8c6c0f0c0f00000","机":"0000g300g3v1g3v1g3j1sfj1sfj1g3j1g3j1o7j1o7j1ofj1svj1ujh1kjhdkjhdgrhdgvgfgb070000","上":"00000o000o100o100o100o100o100ov30ov30o100o100o100o100o100o100o10svv7svv700000000","環":"00000ov3srv7urq6oov7oov7o000osv7s100spv3oov3oo03oov3ogv3orr7uvp3cgn70o770g000000","（":"000000000006000300g300g100g100o000o000o000o000o000o000o100g100g10003000700060000","西":"00000000svv7svv70c600c60ovv7ovv7oc67oc67oe67o7u7o3u7o007o007o007ovv7ovv7o0030000","港":"00008gh1ohp1ovv70tv70gp10gp1cuvfsvvfgoh10sv30uvfgvp7gnv1ohv0og16sg16sgv780v30000","城":"0000g0o3o0o7o0o6osv7osv7sfo0sfo0osv6osv6ocu7ocu3odq3ofr1svr5surd06sd06e702670000","）":"00000000c000o000o100g100g100030003000300030003000300g300g100g100o000s000c0000000","筲":"0000g1e0ovu7ovv7s6j1c6g1gjh1gnt10nd0gvv1gvv1gvv1gvv1g1g1gvv1gvv1g1g1g1s1g1s00000","箕":"0000g160ovu7ovv7cnr1c3p0ovv3ovv303o00vv00vv00vv00vv003o0svv7svv7gfu1s3o7o0g30000","灣":"00000421s661srv7gfg30cf70uv7c2g4scv5ovt705v00sv3g003otv3oc00ouv7s007c0s380s30000","成":"000000n000v30073ovv7ovv7o070o063ovm3ovm3osu1osu1osu0oss0sfe6sev6cgv7cor78gg30000","都":"000003000jv7svv7svf60re70ve3svf3svv307u3ove7sve6soe6ove6ove6oou7ovu3ove0oge00000","站":"0000g1c0g3c003c0sfc0sfs700s7c6c086c0o6c0omv7omv7om16on16gv16sv16shv70gv70g160000","郫":"0000060007s7svt7svd6cmd6svd3svd3cmd3svd3svd6gfc6occ6svf6uvv70cs30cc00cc00cc00000","县":"000000000vv10vv103g10vv10vv103g10vv10vv103g103g1svv7svv70ec007o1ovv3ovv700020000","江":"00000000o100ovv7grv700e000e0c0e0s1e0o1e000e000e003e003e0g3e0o1e0otvfssvf00000000","北":"000004600e600e600e600e67sfm7sfu30eu00e600e600e600e60of6esf6ece660eu70eu700000000","T":"000000000000gvv0gvv00o100o100o100o100o100o100o100o100o100o100o100o10000000000000","2":"0000000000000o300u700ee000e000e000e000e000700g700g300o100s000uv00uv0000000000000","航":"000003c0g3c0ofs0ovv7osv7od00ofv3odv3sfj3ufj3ocj3odj3cfj3ccj7ccjfcsjfcv1f4m170000","楼":"0000g1c2ghd7ghd3gpv7svv7s3v1ghv3ord7orc6o760svv7spv7uhj1khr1ghv1g1v3gtn7gp020000","磁":"00000g11ujj3s3j1o0h1osvfosv7ogh1srg1sru6crr6evv7cvp3cjh38rj7ovq6osv78sud00000000","浮":"000080g3otv7ovf109630s630om3so61stv3gsv300o101c0gvv7gvv7o1e0o0e0s0e0cgf00g700000","高":"00000g100g10svv7svv70vv0gvv1g3o1gvv10vv0ovv3svv7s007suf7suf7suf7suf7s6o380g10000","铁":"0000g0o0o1r0ofr0svv7egv7snp0ovp0g1o0ghv7svv7sfs0g1s1g1u1g9m3gf73gv37gj16g0000000","巴":"00000000ovv3ovv3ogh3ogh3ogh3ogh3ogh3ovv3ovv3o0g3o000o000o006o107ovv7gvv300000000","沟":"00000g10op10or10gpv70sv70c06cu36sn36og160gd70oc70rf7gvv7gpp7o107s003s0s380s10000","香":"000000u0gvv1gv300g10svv7svv70uf00nt0ojp3shh7svv7gvv1g3o1gvv1gvv1gvv1gvv103g10000","兴":"000008000s07co07soh3ooh3ohh1gho1g1s00000svv7svv7000007c007s0g3o3s1g3s00780020000","工":"000000000000ovv3ovv30o100g100g100g100g100g100g100g100g100g10svv7svv7000000000000","街":"0000gh10ohh7osn7cs70ch10gh10ovv7ovv7sh13uh13st73ov73oh13oh13ot73ovf3ofo3o0o10000","华":"000006200773g3v7o3v1srf0sr70037603v703u301000g100g10svv7svv70g100g100g100g100000","乐":"000000o1gvv3gvf0g100oh30oh30oh30oh30ovv7ovv70g300hj0gjj1ohj3sg37sg378s160s100000","保":"000003000rv7grv7gp07op07spv7spv7s1e0k1e0gtv7gtv7g1v0ghv1gpv3gte7gveeg5e4g1e00000","顺":"00000000csv7cdv7cds0cdv7cdv7cd36cdr6cdr6cdr6cdr6cdr6cdv6cds1cdu3ec776s3640100000","白":"00000o100o100o10ovv3ovv3o1g3o0g3o0g3o1g3ovv3ovv3o0g3o0g3o0g3o1g3ovv3ovv3o0g30000","马":"00000000ovv0ovv000o003o003o0g3o0g3o0gvv7gvv700070007svf7svf3000300g300u300u10000","石":"000000000000svv7svv70e000e0006000700gvv3gvv3o303s303c303030303030vv30vv303030000","厂":"00000000ovv7ovv7o100o100o100o100o100o100o100o100o100o000o000s000s000c00080000000","苹":"000007c0svv7svv707c00280ovv3ovv3ghh1gjp10jp00jp0svv7svv70g100g100g100g100g100000","果":"00000000gvv1gvv1ghh1gvv1gvv1ghh1gvv1gvv10g10svv7svv70sf00vv0onp3shh7sg160g100000","园":"00000000svv7svv7s007suf7suf7s007svv7svv7sc37sc37ser7s7v7s3u7s007svv7svv7c0070000","仓":"00000g100o100o300s700ee0g7s1s3o7svv7svv203o003s003s003v003f103g30vv30uv100000000","新":"0000030203s7svu3sv60oc60oc60svu7svv70363sv63sv630363of73cr73cr330333g333g1030000","桥":"0000g103ghv3ghv0g1e0s760svv7gpv7o3j3on33ov17srj7s1j1m1j1k1j1ghj1ghh1gph1gpg10000","火":"000000000g100g100g100g10gh17gp13oph3ooh1ooh10o300s700e700ee0g7s1s3o7s1g780000000","车":"00000s000s000c00svv7svv707000330g330ovv3gvv3003000300030svv7svv70030003000300000","清":"00008060stv3otv700600sv34ov3suv7svv7gov30sv3gs03gtv3gtv3otv3osv3ss03cso30co10000","湖":"00000000oos7ops7gpc60uf60uv7sos7soc6goc60uf60uv7g7v7o7f6ouf6ouf6s666c4m700230000","澜":"00000400oeu7otu7g94606660uv6c666smv6omv60mv6gmn6gnv6o6f6omv6sum7c666c6m706g30000","三":"000000000000ovv3ovv30000000000000000gvv1gvv100000000000000000000svv7svv700000000","亚":"00000000svv7svv70ee00e608e63se63oe63oem3ofm3gfu1gfu1gfu00e600e60uvv7uvv700000000","建":"00000060srv3srv3g363gtv7otv7o063srv3srv30rv3crv3s360otv7otv7o360of00suv7cov70000","游":"00008so0soo0opsfgvvf0uf00ce0scs7ssr70s330cj1gcvfo7vfo6j1o6j1smj1cjh1crt18pp10000","客":"00000g100g10svv7svv7cs07cuv70vv0ofe0os700s700vv7s7s7svv30vv003o00vv00vv003o00000","中":"00000g100g100g10ovv7ovv7og17og17og17og17og17ovv7ovv7og170g100g100g100g100g100000","心":"000008000s000o100g70007006208e03oeg3oe03oe07se06se06ceoeceo00eo00uv00sf000000000","玉":"00000000ovv3ovv30g100g100g100g100g10ovv3ovv30g900gt00gp10gh30g11svv7svv700000000","雪":"00000000ovv3ovv3svv7svv7cg16cvt6cg16gvt10nt0gvv1gvv100g1gvv1gvv1gvv1ovv100g10000","岗":"00000g10og13og13ovv3ovv30000ovv3ovv3o0c3o6e3ou73oo33oo73ouf3ofc3o603o0s3o0s30000","林":"000003o003o003o003o0svv7svv7g3s1g7s1ofu1ofu3ofv3s3r7ejr64jp60jo003o003o003o00000","岳":"000000s0gvv1gv70g100gvv3gvv3g1c0g1c0g1c0svv7svv70g10og13og13og13ovv3ovv300030000","屈":"00000000ovv3ovv3o003ovv3ovv3o060oc63oc63oc63osv3osv3o662s667s667cuv7cuv700030000","庄":"00000g300g300030ovv7ovv7o020o070o070ouv3ouv3o070o070o070s070s070cvv7cvv780000000","定":"00000g100g10svv7svv7s007c007cvv70vv00g10gj10gjv1gjv1gj10gn10ov10ou10ssv7cgv70000","海":"00000g00op10orv70tv70c000uv3csv3sp63ooc30uvf0uvfgp63gtc3otv7osv7s0g3c0s100s00000","奥":"00000g10gvv1ovv3ohh3ont3oln3ovv3ovn3ovv3ont3gg11svv7svv70s700ue0ofu7s7o7s0070000","体":"00000160g360g360g160otv7otv7s1v0uhv0shv1shv1opm3ot63od67ovvfonv5o160o160o1600000","门":"0000g000otv7gvv703078107s007s007s007s007s007s007s007s007s007s007s007s0s7s0o30000","嘴":"000000j00cv7sdv7sdr4cvv7cv73chv0cpv1cvo1cvv7cpc6spv7spv7cov7cov70cc60cs704430000","群":"00000022sf67of63gd63svv7uvv7gdo0ofo0sfu7o0u7o0o0svo0svvfsovfooo0ovo0ovo0o0o00000","杨":"0000g100gpv3gpv3o1s1s7e0sj70opv7orv7o7r6onr6sjp6spd6utc6k966g177gh37gpp3gpo10000","安":"00000o100o10svv7svv7s007so070s000s00svv7svv707s007e0gv700s700sv0gvu3s7o7o0030000","嘉":"00000g10svv7svv7gvv1ovv30000gvv1g1g1gvv10es0svv7svv70300ovu3svu3op63suu346u30000","南":"00000g100g10svv7svv70g10ovv3ovv3oc63oc63oc63ouf3ouf3og13ouf3ouf3og13ogp3o0o10000","小":"00000g100g100g100g100g10ghp1ghh1ohh3ohh3oh17sg17sg16cg1e8g160g100g100u100u000000","平":"00000000ovv3ovv30g10ghh1gjp10jp10jp00g10svv7svv70g100g100g100g100g100g100g100000","岛":"00000o100o10gvv1gvv1g5o1gtt0ght0g100gvv7gvv700068c46oc66oc67ov77ov7300u300o10000","前":"000003o003o107s0svv7svv70000ov43ove3ooe3ove3ove3ooe3ove3ove3oo03oo03ouo3oeo10000","景":"00000000gvv1g1g1gvv1g1g1gvv10o10svv7svv70vv0gvv1g1g1gvv1gvv10j90ojt1sth78s120000","坤":"0000g0c0o1c0o1c0opv7opv7svc7svc7opv7opv7opc7opc7ovv7svv7spc6c0c000c000c000c00000","郡":"00000000svu7svu7gre6svf7svf3gpe3svu1svu3o1e7ove6sve6upe6spu7spu3gve0gve0g1e00000","分":"000000000ec007s007o0g3o1o3g3s107svv7ovv30so10so10co10eo10eo107o0g3o0s1v0o0f00000","学":"00000hh1gjh1gjr1svv7svv7c006c0060vv00vv000700g30svv7svv70g100g100g100u100u000000","院":"000000c0s7c0svv7cvv7cr06cr06sjv3cjv3c300cuv7cuv7c7r1s3r1s3r1cgr5copdcso7ccg70000","区":"00000000svv7svv7s000s4o1seo0sss0sof0sg70sgf0sov0sus1sfo1s6g1s000svv7svv700000000","泰":"00000g100g10ovv3ovv3gvv1gvv30c00svv7svv7gjp1ohh3sjpfcnv60uf0gvv1onp3os110o000000","达":"00000060s060o060o160gsv70sv70060s170s1f0g1v0ghr1gph3gt07od02s700cvv7cov700000000","地":"0000g0c0g1c0ghd0ghd0ghd7snt7snv7gpf6gtd6gtd6ghd6gnt7ond3uhd4cg1e4g160gv700v30000","丰":"00000g100g100g10svv7svv70g100g10ovv3ovv30g100g10svv7svv70g100g100g100g100g100000","普":"000003o007s0ovv3ovv3gdm1gdm1gdm1svv7svv70000gvv1gvv1g1g1gvv1gvv1gvv1gvv1g1g10000","者":"00000o000o03ovv3ovv10os00oe0svv7svv70s100vv1svv1s7g14vv10vv107g10vv10vv103g10000","黑":"00000000gvv1gvv1gnt1gnt1gln1gvv1gvv10g10ovv3ovv30g10svv7svv7o9m3oc63sc678c660000","大":"00000g100g100g100g100g10svv7svv70o300o300s700s700ee00ee007s0g3o3s3g7s00780020000","汤":"00000000otv1ovv101s000f00g70ssv7spv7ggr60gt60od6gtc6gf67od77o033og33ssp308o10000","逊":"000000g08up1sup1opp1gos30ou70ov7svv7svu7gpu7gprdgpq1gpo1gvs0ofs0sf04cuv74ov70000","轮":"0000g1c0g1u0s7u0s7v1o0j3oj33or17cr36sfj1s7r303v103f0sf30s736433603v703u303000000","得":"00000jv3grv3op03sov3cov30rv3grv3o100stv7utv7s1o1gtv7gtv7gho1ghp1ghr1g1u1g1s00000","李":"00000g100g10svv7svv70uf0gnt1sjp7sg170vv00vv000700g30svv7svv70g100g100u100u000000","寨":"00000g10svv7svv7c446see7gvv10ee0gvv10ce0svv7svv7gjp3svv7cvv20id0gjt0oth10s000000","育":"00000g100g10svv7svv707s0ovv1ovv3g001gvv1gvv1g1g1gvv1gvv1gvv1gvv1g1g1g1v1g1u00000","馆":"0000o0c0o0s0ovv7ovv7cu06cmv7cjv3sh13kh13ghv3ghv3gh10ghv7glv7gn16ojv7ogv70g160000","狮":"00000000shv7shv7olh1skh1ulv7slv7gln7gln7otn7svn7stn7kpm7gpm7gpm7gdk1sfg1s6g10000","子":"00000000gvv1gvv300s100f00g700g300g10svv7svv70g100g100g100g100g100g100u100u000000","洋":"00000g01ooh3ohh1gjj10tv70sv7c0e0s1e0opv30ov300e0g1e0gtvfotvfo0e0s0e0c0e000e00000","康":"000000300030ovv7ovv7osv1ouv3o033ovv7ouv7ouv3ouv3o673oen3ssv1cuv1c7j7ep374o300000","苏":"000006c006c0svv7svv706c00o100o10ovv0ovv00oo0gpo3gto3oco7seo687o6g3s0shv0o0f00000","农":"000000100g300g30svv7svv7so17ss170s300ej3g7v3o3u0u3e0c3s003s10np30vj7gv0701000000","批":"0000gho0gpp0gpp0gpp0svp0svp6gpp7gpv3gpv1svp0svp0spp0gpp0gppegpr6gpv7spp7s8000000","发":"00000gh0gjp1gph3gp11ovv7ovv70s000s000sv30uv30uo10vp1gjv0ohf0shv0cuv30uo706060000","市":"00000o100o100g30svv7svv70g100g10ovv3ovv3oh13oh13oh13oh13ohh3oht3oht10g100g100000","旺":"00000000svv7svv7c6c0c6c0c6c0c6c0s7c0snv7cmv7c6c0c6c0s7c0s7c0c0c0cov70ov700000000","疃":"000000c0s7c0svv7snv7s7j3svvfsvv7snv7snv7snv7snd7snd7snv7snv3snv7c0c00ov70ov70000","屯":"00000g100g100g10svv7svv70g10ogh3ogh3ogh3ogh3ovv3ovv30g100g160g160gv700v300000000","門":"00000000sfu7sfu7sfu7sfu7sc67sfu7sfu7s007s007s007s007s007s007s007s007s0s7s0o30000","碼":"00000000svv7svv7ohp0ogv3ogv3ogp0onv3snv3smp0umv7umv7sm06omv7ova7ova6o8g700g30000","頭":"00000000svv7svv700s0sfv7sfv7cc36ccv7sfv7sfv786v7o636o6v7oev7of21s7n7co3f0g040000","元":"000000000000gvv3gvv3000000000000svv7svv706600660066007600766g366o1e6s1u7c0s30000","朗":"0000030003u7svu7sv66so66svu7svu7so66sv66sv66s4u7s6u7se76se76sv36sv37spr7c0h30000","友":"00000c000e000e00svv7svv70e0006000uv10vv10fo10vo0grt0ghf0oh70sgv0suv7cuo706020000","愛":"000000u1ovv1ovh10jp0svv7svv7co16sfr7gfs3otn3os310uf00vv0ofe0os700uv0svv7o1o30000","天":"000000000000ovv3ovv30g100g100g10svv7svv70o300o300s700ee00fu0g7s1s3o7s1g780020000","逸":"00000g10cgv0sov0ots0guv30sv30s63st63stv3gpv3g1v1ghf3gpd6gts7g5o3sf00cuv74ov70000","黄":"000006c0ovv3ovv306c006c0svv7svv7gvv1gvv3ghh3gpj3gvv3ghh3gvv3gvv10fs1s3o7o0030000","道":"00000gg1cgp1ssv7otv7g0600ov30ov3sp03spv3gpg3gpg3gpv3gp03gpv3gpv3sf00cuv74ov70000","民":"00000000ovv1ovv1o0g1o0g1ovv1ovv1og30og30ovv7ovv7o070o070o062ooe6ovs7svs3o1o30000","之":"00000g000o100g300g30ovv3ovv300o100s000e000700g300o100u00gf00of00suv7cov700000000","家":"00000g100g10svv7svv7c006svv60vv00ug1gvp1ort18sv0gfv0srr08sr1gfj3s337ss360o100000","长":"0000030003o103s103f00r700j100300svv7svv703300370037003e003s00vp3gvh7gf0701000000","影":"00000000ov13ogh3ovt1ogv0ovd00607svj3svr100s0ovd0og16ov17ovg3ouo1smt1snf003400000","電":"0000gvv1ovv30g10svv7svv7cnt6cg16gnt10000gvv1gvv1gph1gvv1gvv1gvv7gh160gv700v30000","車":"00000g100g10svv7svv70g10gvv1gvv1gvv1gvv1ghh1gvv1gvv10g10svv7svv70g100g100g100000","廠":"000000300030ovv7ovv7o8o0ofr0ovp0ost7ovv7ovf6o3v3svv3cnj3cnj1cvj3c7r7ejf64h540000","鸠":"0000g0c0o0c0ogv3ogv3snf3snv3omb3omr3omj1omv7ouv7oe06oe06cnv6civ7e00740o300o10000","兹":"000003o007o007s0svv7svv703c0g1c0od61ocn3sfv1s7v103s0gfc3ode3ovv7svv7spf600000000","春":"00000o10ovv3ovv30o00ovv3gvv30c00svv7svv7g7s0ovv1svv7svv70vv003o00vv00vv003o00000","1":"0000000000000g300s300s300g300g300g300g300g300g300g300g300g300uv00uv0000000000000","号":"00000000gvv1gvv1g1g1gvv1gvv100000000svv7svv707000vv1gvv100o100o100o00gv00gf00000","8":"0000000000000o300sf00ec00ec00cc00se00o700s700ee006s006s00es00sf00o70000000000000","凤":"00000000ovv3ovv3o1g3o1g3ovv3ovv3o1m3o4m3oun3ooj3ogj3oo73osf7seefc64fc00600000000","凰":"00000000ovv3ovv3ogh3ouv3o6s3ouv3o6s3ouv3o003ouv3ovv3og13ouf3suffcvvfcvvf40060000","古":"00000g100g100g10svv7svv70g100g100g100g10gvv1gvv1g1g1g1g1g1g1g1g1gvv1gvv1g1g10000","等":"0000g160ovu7svv7cjr1cih0gvv1gvv30g10svv7svv700s000s0svv7svv707s00es00cv000f00000","待":"000001c0g3c0opv7sov7c3c003c0gvvfotvfs1g1u1g1stv7ktv7ghg1gph1ghj1g1j1g1s1g1s10000","沧":"00000060o1e0o3f0gjv00op10sg3cu07svv7opv10og10pg10ru1grs0gp06op07sov7ogv300000000","智":"0000o000ofu3svu7c367sv67sv67g767ovu7ssu7c000gvv1gvv1g1g1gvv1gvv1gvv1gvv1g1g10000","试":"000000o2o0o7o1o6g3o60tv70sv7s1o0s1o0gpv0gpv0ghp1ghp1ghp1gnv5gvnforn7o90700030000","验":"000000c0s7c0s7u006v1cmj3cu1fcuv7c2u5c300sfd6sv960cr6gfr3u7b346g10mv7gnv7g3000000","静":"00000360sf60svv103v1svr1ofv3uvv7sfc6ofv7svvfccc6sfc6scv7scv7sfc2ccc0cef0c6600000","调":"00000000oov7opv7gr460pu60ov6spc6spv6gpv7gp06gpv6gdv6gfr6gfv6ofv6of36o6g704g30000","库":"000000300030ovv7ovv7og10og10ouv7ouv7os40oce0ouv3osv3o0e0svv7cvv7c0e0c0e000600000","永":"000004000u100s700070gv30gv100g330gj7snr3snv00nf00jf0gjt0ohp1shh7sg178u120s000000","停":"000003600vv7gvv7g100opv3sov3sov3uov3s000ouv7ouv7o606osv7oov1o0e0o0e0ogf0og700000","电":"00000g100g100g10ovv3ovv3ogh3ogh3ovv3ovv3ogh3ogh3ovv3ovv3og160g160g160gv700v30000","茶":"000007s007s0svv7svv70nt00o300s700fu1snp7sh17gvv1gvv10g100nt0gjp1ohh3os130s100000","餐":"000003000vv3g7u3ofm1ccu1k7v3gj73st70cfu1snt7svv70vv00vv00vv103v30vv1gvp303010000","廳":"00000g10ovv7ovv7o000ovv7oru7ouo0oqu7oua7ouu7sv00sov7svu7cqo2cvv6cqf7uvf74os10000","藥":"000006c0svv7svv70md0ggh1osn1svv6stv3gdm3ovn7svv70i10svv7svv70vf0ont3shh78g120000","房":"00000g100g10ovv3ovv3o003ovv3ovv3o030o070ouv7ouv7oo10oov3sov3ssg3ceg3e7u1c2s00000","雲":"00000000ovv3ovv1svv7svv7cg16cnt6cg16gnt10g10gvv1gvv1svv7svv707s0gvv1gvv3g1010000","銀":"00000300g3v7o7v7su36ssv7s7v7o736g136sfv7sfv7g5r2sfr7s7r3o7j1ofr3svf7shf60g100000","行":"00000300gjv7ohv7s100s200c7000700grv7opv7s1g1u1g1s1g1g1g1g1g1g1g1g1o1g1u1g1u00000","風":"00000000ovv3ovv3o1k3ovv3ovj3ohh3ovv3ovv3omt3omt3ouv3ouv3ogd3ooffsvffcvofc0060000","酒":"00008000svv7ovv7g0r000r00sv7ssv7sdb6ocb60sp70sp7gd06otv7osv7oc06ssv7csv70c060000","店":"00000g300030ovv7ovv7o000o030o030o0v7o0v7o030o030ouv3ouv3s603s603cuv3euv306030000","開":"00000000sfv7sfv7sc77sfv7sc77sfv7sfu7suf7suf7sc67sc67svv7svv7sc67se67s6u7s2m30000","業":"0000gc61gdm3gdm1svv7svv706c0ovv3ovv30g10gvv1gvv30g10svv7svv70uv0ont7shh78g120000","商":"00000g100g30svv7svv706c00ec0ovv3ovv3oc63oee3o7s3ovv3ouf3o6c3ouf3ou73o0o3o0o10000","花":"000006c006c0svv7svv706c0064007700773g3v3o3v1s3f0sr700r70037e037603v703u703000000","園":"00000000svv7svv7cg16cuf6cg16cvv6c006cuf6c6c6cuf6cor6cuf6sjt7cg06svv7svv7c0060000","書":"00000g10gvv10gh1svv7svv70gh1ovv10g10ovv3svv7svv70000gvv1g1g1gvv1g1g1gvv1g3g10000","局":"00000000ovv1ovv1o1g1ovv1ovv1o100o100ovv7ovv7o007ouf7ouf7s6e7suf3cuf3c6o300o10000","黃":"000006c0ovv3ovv306c00uf00uf0svv7svv7gvv1gvv1ghh1gvv1gph1gvv1gvv107s1s3o7s0030000"};
const digit=['f99999f','2622227','f11f88f','f11f11f','999f111','f88f11f','f88f99f','f112244','f99f99f','f99f11f'];
const square=(x)=>x*x;
const minus=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
function unit(a){const len=Math.hypot(...a)||1;return a.map(x=>x/len)}
const steel=0x83949d,milk=0xf1ede2,ice=0xe7eef5,deep=0x25334a,dark=0x3e4955,concrete=0xb9bfbe,warning=0xffbf38,glass=0x759eb2;
const greens=[0x95ba48,0x478650,0x64a662,0x4e9257,0x7aab54,0x56853d];
const paints=[0xeeeeec,0x276799,0xabcad1,0xca4236,0x488176,0xf3c349];
const building=[0xe0d7c6,0xeff1e9,0xbed0d1,0xc8bba5,0xd4d6d1,0x9daab2];
const windows=[0x60859e,0x7499ae,0x8bb5c6,0x4c697d,0x93bacc,0x94b4c3];
const neon=[0xbd3a3e,0x1e6c72,0x385272,0xe2892f];
const shop=['茶餐廳','永安藥房','雲海銀行','港風酒店','電車','花園書局'];
const climate={
 snow:['ccold','cc54','lj','sy','bs1','cdsky'],
 fall:['bjx','njql','ts','fhm','dlold','teda','byd'],
 spring:['cdt','gzhp','wht','whsky','whc','ws','szu2','wu2','csm','red'],
 sea:['dl202','qd','lr5','sytr','gzh','smt','cq2','cq3','wu1','hs','njhx','sjt','szu1'],
};
window.cityRoute=function cityRoute(card){
 const {key,kind,city}=card,mode=card.trackKey||kind;
 const km=new Set(Object.keys(climate).filter(c=>climate[c].includes(key)));
 const snow=km.has('snow'), fall=km.has('fall'), spring=km.has('spring'), sea=km.has('sea');
 const tram=mode==='tram'||kind==='heritage', sky=mode==='sky', hk=key.startsWith('hkt'), cq=city==='重庆';
 const accent=parseInt(card.color,16)||0x3f8185;
 const length=card.formation.reduce((a,c)=>a+c.length,0);
 const ground=tram?.236:sky?-7.8:cq?-13.0:-8.85;
 let seed=12881;
 for(const s of key)seed=Math.imul(seed,31)+s.charCodeAt(0);
 const rnd=()=>((seed=(Math.imul(1664525,seed)+1013904223)|0)>>>0)/4294967296;
 const choose=palette=>palette[Math.floor(rnd()*palette.length)];
 const range=(a,b)=>a+(b-a)*rnd();
 // Interleaved stream. Growing in slabs avoids allocating a separate JS object per vertex.
 let data=new Float32Array(900000),ptr=0;
 function quad(p,q,r,s,n,c,e=0){
  if(ptr+60>data.length){const more=new Float32Array(data.length+600000);more.set(data);data=more}
  const red=((c>>>16)&255)/255,green=((c>>>8)&255)/255,blue=(c&255)/255;
  for(const v of [p,q,r,p,r,s]){
   data[ptr++]=v[0];data[ptr++]=v[1];data[ptr++]=v[2];
   data[ptr++]=n[0];data[ptr++]=n[1];data[ptr++]=n[2];
   data[ptr++]=red;data[ptr++]=green;data[ptr++]=blue;data[ptr++]=e;
  }
 }
 // Facing the driver at -Z, or facing the tracks on either side.
 function plate(x,y,z,w,h,c,e=0,dir=0){
  const u=dir?0:w/2,v=dir*w/2;
  quad([x-u,y-h/2,z-v],[x-u,y+h/2,z-v],[x+u,y+h/2,z+v],[x+u,y-h/2,z+v],[dir,0,dir?0:-1],c,e);
 }
 function top(x,y,z,w,d,c,e=0){
  quad([x-w/2,y,z-d/2],[x-w/2,y,z+d/2],[x+w/2,y,z+d/2],[x+w/2,y,z-d/2],[0,1,0],c,e);
 }
 function box(x,y,z,w,h,d,c,e=0){
  const a=x-w/2,A=x+w/2,b=y-h/2,B=y+h/2,f=z-d/2,F=z+d/2;
  const p=[a,b,f],q=[A,b,f],r=[A,B,f],s=[a,B,f],P=[a,b,F],Q=[A,b,F],R=[A,B,F],S=[a,B,F];
  quad(p,s,r,q,[0,0,-1],c,e);quad(P,Q,R,S,[0,0,1],c,e);
  quad(p,P,S,s,[-1,0,0],c,e);quad(q,r,R,Q,[1,0,0],c,e);
  quad(p,q,Q,P,[0,-1,0],c,e);quad(r,s,S,R,[0,1,0],c,e);
 }
 function beam(a,b,w,c,e=0){
  const D=unit(minus(b,a)),U=unit(cross(D,Math.abs(D[1])>.95?[1,0,0]:[0,1,0])),V=cross(D,U);
  const map=(p,i,j)=>p.map((v,k)=>v+w*.5*(i*U[k]+j*V[k]));
  const offsets=[[1,1],[-1,1],[-1,-1],[1,-1]];
  const aa=offsets.map(p=>map(a,...p)),bb=offsets.map(p=>map(b,...p));
  for(let i=0;i<4;i++){
   const j=(i+1)%4;quad(aa[i],aa[j],bb[j],bb[i],unit(cross(minus(aa[j],aa[i]),D)),c,e);
  }
  quad(aa[3],aa[2],aa[1],aa[0],D.map(v=>-v),c,e);quad(...bb,D,c,e);
 }
 function glyph(letter,x,y,z,size,c,e=1,side=0){
  const mask=han[letter];if(!mask)return;
  const u=size/20;
  for(let j=0;j<20;j++){
   let bits=parseInt(mask[j*4+3],32)*32768+parseInt(mask[j*4+2],32)*1024+parseInt(mask[j*4+1],32)*32+parseInt(mask[j*4],32);
   for(let i=0;i<20;i++)if(bits>>i&1){
    const start=i;while(bits>>(i+1)&1)i++;
    const l=(start+i-19)*.5*u;
    plate(x-(side?0:l),y+(9.5-j)*u,z-side*l,(i-start+1)*u,u,c,e,side);
   }
  }
 }
 function digits(num,x,y,z,height,color){
  const s=String(num),u=height/7;
  for(let i=0;i<s.length;i++){
   const bits=digit[+s[i]];
   for(let j=0;j<7;j++)for(let k=0;k<4;k++){
    if(parseInt(bits[j],16)&(8>>k))plate(x+((s.length-1-2*i)*2.5+1.5-k)*u,y+(3-j)*u,z,u,u,color,1);
   }
  }
 }
 function tree(x,z,h,flavor){
  const green=choose(greens),tone=flavor?choose(flavor):green;
  const y=ground;
  box(x,y+h*.41,z,.42,.82*h,.42,0x745039);
  top(x+.38,y+.034,z+.47,2.5,2,0x628558);
  if(snow){
   for(let i=0;i<4;i++){
    const y0=y+h*(.46+i*.175),w=(4.75-i)*.76;
    box(x,y0,z,w,.21*h,w,0x306455);box(x,y0+.11*h,z,w+.01,.15,w+.01,ice);
   }
  }else if(key==='sytr'){
   for(let i=0;i<6;i++){
    const a=i*Math.PI/3,dx=Math.cos(a),dz=Math.sin(a);
    beam([x,y+h*.83,z],[x+1.15*dx,y+h*.98,z+1.15*dz],.414,tone);
    beam([x+1.1*dx,y+h*.98,z+1.1*dz],[x+2.1*dx,y+h*.85,z+2.1*dz],.496,tone);
   }
  }else{
   const r=.31*h;
   for(let j=0;j<5;j++){
    const a=j*Math.PI*.50;
    const x0=x+Math.sin(a)*(j===4?0:r*.59),z0=z+Math.cos(a)*(j===4?0:r*.59);
    box(x0,y+h*(j===4?1:.798)+range(-.21,.17),z0,r*1.29,r*1.17,r*1.29,j===4&&flavor?choose(flavor):tone);
   }
  }
 }
 function skyline(x,z,w,h,d,detail,heritage){
  const s=x>0?1:-1, wall=heritage?choose([0xa55846,0xe4c092,0xd09b62,0xaeb59e]):choose(building);
  const pane=choose(windows),near=x-s*w/2,levels=Math.min(17,Math.floor(h/2.85));
  box(x,ground+h*.5,z,w,h,d,wall);
  box(x,ground+h+.21,z,w+.36,.45,d+.24,concrete);
  if(detail){
   box(x,ground+h+.81,z,w*.52,1.34,d*.45,steel);
   if(rnd()<.44)box(x,ground+h+1.73,z,.134,3.56,.134,deep);
  }
  for(let i=0;i<levels;i++){
   const y=ground+(i+.59)*h/levels;
   const win=(h/levels)*(heritage?.49:detail?.66:.79);
   plate(near-s*.023,y,z,d-.85,win,pane,0,-s);
   plate(x,y,z-d*.5-.01,w-.71,win,pane);
   if(detail&&i%3===2)plate(near-s*.039,y,z+.19*d,.9,win,0xffdc8a,1,-s);
  }
  if(!detail)return;
  for(let i=-3;i<=3;i++){
   plate(near-s*.047,ground+h/2,z+i*d/8,.26,h,wall,0,-s);
   plate(x+i*w/8,ground+h/2,z-d/2-.036,.21,h,wall);
  }
  if(heritage){
   box(near-.43*s,ground+2.71,z,1.04,.38,d-.4,choose(neon));
   plate(near-s*.041,ground+1.37,z,d-.99,2.25,0x394c52,0,-s);
   for(let i=-3;i<=3;i++)plate(near-s*.074,ground+1.37,z+d*i/8,.087,2.55,deep,0,-s);
   const shopName=choose(shop), x0=near-s*1.11, z0=z-.35*d;
   box(x0,ground+5.714,z0,1.43,4.94,.47,deep);
   plate(x0,ground+5.714,z0-.251,1.29,4.79,choose(neon));
   for(let j=0;j<shopName.length;j++)glyph(shopName[j],x0,ground+5.714+(shopName.length-1-2*j)*.528,z0-.274,1.055,0xffe7a7);
  }
 }
 function car(x,z){
  const c=hk?0xce3a3c:choose(paints);
  box(x,ground+.537,z,1.75,.579,3.862,c);
  box(x,ground+1.018,z-.09,1.536,.54,2.161,0x3a566d);
  box(x,ground+1.325,z-.09,1.619,.13,2.194,hk?milk:c);
  box(x,ground+.398,z,1.78,.149,3.969,steel);
  for(const s of [-1,1]){
   box(x+s*.816,ground+.298,z+1.18,.211,.598,.618,dark);
   box(x+s*.816,ground+.298,z-1.18,.211,.598,.618,dark);
   plate(x+s*.554,ground+.626,z-1.945,.396,.19,0xffefbd,1);
  }
  if(hk)box(x,ground+1.462,z,.568,.186,.32,warning,1);
 }
 function lamp(x,z){
  const s=x>0?1:-1,h=5.3, y=ground;
  box(x,y+h*.5,z,.145,h,.174,steel);
  box(x,y+.52,z,.272,1.04,.284,dark);
  beam([x,y+h-.58,z],[x-s*1.154,y+h+.282,z],.118,dark);
  box(x-s*1.498,y+h+.30,z,1.04,.21,.39,steel);
  box(x-s*1.491,y+h+.176,z,.947,.062,.345,0xfff5c9,1);
 }
 // Garlands of planter beds, autumn foliage, snow or riverside lawns.
 const leaves=spring?[0xea9baf,0xf4aebc,0xf7ccd2,0xc77596,0xb9cf69]:fall?[0xe1a53e,0xd25c30,0xba502f,0xdda349,0xa5ac48]:null;
 const pavement=snow?ice:0xc4c2b9;
 top(0,ground,255,500,850,snow?0xdae7ef:0x8baf65);
 top(0,ground+.006,235,tram?6.4:10.4,672,tram?0x9a9d98:0x72984d);
 if(sea){
  top(57,ground+.038,233,85,658,0x5fa0b8);
  box(14.352,ground+.18,240,.589,.83,640,concrete);
  for(let j=0;j<113;j++)top(range(17,74),ground+.072,range(7,516),range(.9,4),.276,0x9bcede);
 }
 for(const s of [-1,1]){
  const water=sea&&s===1;
  const road=!water&&!sky;
  if(road){
   top(s*7.54,ground+.018,235,7.8,671,0x616a73);
   top(s*4.16,ground+.041,235,.102,669,0xe5e0c2);
   top(s*11.5,ground+.045,235,.216,669,0xe2dbc4);
   top(s*13.2,ground+.047,235,3.2,667,pavement);
   for(let j=0;j<93;j++)top(7.66*s,ground+.04,j*6, .125,2.642,milk);
   for(let j=0;j<17;j++){
    const z=range(3,14)+j*27.912;
    const curb=(s<0&&(z<9||z>414-length&&z<430))||z>165&&z<272;
    car(s*(j%2===0&&!curb?5.82:9.6),z);
   }
  }
  const strip=hk?0xbdbcb6:0x79a057;
  if(tram)top(2.51*s,ground+.027,235,2.132,647,snow?ice:strip);
  if(!road)top(s*8.86,ground+.045,257,2.14,609,pavement);
  if(!hk){
   for(let i=0;i<51;i++){
    const z=10*i+range(.1,2),x=road?13.62:tram?6.514:s<0?12.77:10.939;
    tree(s*(x+range(-.896,.837)),z,range(tram?4.533:8.714,tram?8.04:13.81),leaves);
   }
  }
  if(tram)for(let i=0;i<19;i++)lamp(s*(road?11.95:9.85),i*27+11);
  const row=water?71:hk?21:27;
  for(let i=0;i<25;i++){
   const z=22*i+range(.8,5),w=range(8.5,14.4),h=range(10,water?48:hk?26:40);
   if(!hk&&i%6===4)continue;
   skyline(s*(row+range(-1.3,2.7)),z,w,h,range(11.32,18),!water,hk||key==='dlold'||key==='ccold');
  }
  for(let i=0;i<22;i++){
   const z=26*i+14,h=range(23,76);
   skyline(s*(row+26+range(0,22)),z,range(12,21),h,range(13,22),false,false);
  }
  if(!hk&&tram&&!snow)for(let j=0;j<48;j++){
   const z=14+j*5.33;
   box(s*2.747,.484,z,.735,.438,4.678,0x4e8543);
   const petals=choose([0xfce7c5,0xffa44b,0xf3df6b,0xe37b9c]);
   for(let i=-2;i<=2;i++){
    const p=range(2.525,2.923);
    box(p*s,.79,z+i*.889,.282,.191,.298,petals);
   }
  }
 }
 // Support piers. Elevated guideways use the same running surface as the pack.
 if(sky){
  for(let z=-16;z<590;z+=21){
   const x=3.53;
   box(x,(6+ground)*.5,z,.644,6-ground,.92,milk);
   box(x-.338,(4.2+ground)*.5,z,.056,4.2-ground,.529,steel);
   box(x,ground+.491,z,1.512,.982,1.451,concrete);
   box(1.423,5.829,z,4.794,.626,1.002,milk);
   beam([x,4.11,z],[1.233,5.803,z],.456,milk);
   box(0,5.38,z,1.551,.285,.984,dark);
   box(1.42,5.865,z-.508,4.759,.149,.047,accent);
  }
 }else if(!tram){
  const ht=({saddle:-1.21,maglev:-.35,fast:-1.43})[mode];
  for(let z=-20;z<600;z+=20){
   box(0,(ht+ground)*.5,z,1.324,ht-ground,1.266,concrete);
   box(0,ht-.11,z,1.539,.218,1.282,dark);
   box(0,ht-.432,z,2.16,.442,1.65,0xc7c3b3);
   box(0,ground+.59,z,2.2,1.18,1.934,steel);
  }
 }else if(card.panto){
  const h=hk?6.31:5.39;
  box(0,h,243,.034,.025,659,0x4d4443);
  for(let z=-22;z<594;z+=27){
   const x=3.462;
   box(x,(h+ground+.847)*.5,z,.168,h-ground+.847,.168,steel);
   box(x,.915,z,.234,1.31,.244,dark);
   box(x,1.618,z,.242,.14,.25,warning);
   beam([x,h+.714,z],[-.692,h+.601,z],.10,steel);
   beam([x,h-.514,z],[1.762,h+.671,z],.085,dark);
   beam([.661,h+.624,z],[0,h+.021,z],.063,dark);
   box(.566,h+.549,z,.203,.087,.163,0x9e583e);
  }
 }
 // A bridge is a useful landmark halfway between stations.
 function bridge(){
  const arch=cq||key==='smt'||fall||key==='szu1';
  const rise=arch?13.35:18.7;
  for(const s of [-1,1]){
   const x=4.646*s;
   const coat=arch?(cq?0xd34b35:0xc76b49):0xe2e6e6;
   const middle=217.5;
   box(x,ground+1.251,middle,1.403,2.5,89,concrete);
   box(x,ground*.47+.168,middle-37.5,.996,1.32-ground,1.69,concrete);
   box(x,ground*.47+.168,middle+37.5,.996,1.32-ground,1.69,concrete);
   box(x,.516,middle,.761,.584,83.14,coat);
   if(arch){
    for(let i=0;i<16;i++){
     const curve=j=>rise*(1-square((j-8)/8))+.686;
     const z=middle-40+5*i;
     beam([x,curve(i),z],[x,curve(i+1),z+5],.714,coat);
     if(i)box(x,(curve(i)+.7)/2,z,.107,curve(i)-.7,.116,steel);
     if(s>0&&i>2&&i<14&&i%2===0)box(0,curve(i)-.214,z,9.39,.346,.456,coat);
    }
   }else{
    for(const t of [-1,1]){
     const z=middle+t*19;
     beam([x,.517,z],[x*.6,rise,z],.809,coat);
     for(let j=1;j<=6;j++)for(const dir of [-1,1]){
      const topY=rise-j*1.101;
      beam([x*(1-.4*topY/rise),topY,z],[x,.71,z+dir*(20.4-2.74*j)],.074,0xd7c9b6);
     }
     if(s>0)box(0,rise-.121,z,5.89,.773,.738,coat);
    }
   }
  }
 }
 if(!sky&&!hk&&(!tram||sea||key==='cdt'))bridge();
 // Distinct landmarks for Shanghai, Guangzhou, highland and river scenes.
 function pearl(x,z){
  const body=0xb55168;
  for(const dx of [-1,0,1]){
   beam([x+dx*4.89,ground,z+(dx?0:3.255)],[x+dx*1.236,12,z],1.11,concrete);
   box(x+dx*1.222,21,z,.771,36,.724,milk);
  }
  for(const [cy,r] of [[11.6,4.652],[31.97,3.471],[43.484,1.264]]){
   for(let i=-4;i<=4;i++){
    const w=2*r*Math.sqrt(1-square(i/4.55));
    box(x,cy+i*.221*r,z,w,r*.223,w,i===0?milk:i===-1?0x864560:body);
   }
   box(x,cy+1.16*r,z,1.08*r,.433,1.08*r,deep);
  }
  box(x,42.118,z,.424,17.24,.433,concrete);box(x,49.19,z,.262,9.388,.276,body);
  box(x,53.985,z,.341,.31,.38,0xff3820,1);
 }
 function tower(x,z){
  const y=ground;
  box(x,y+23,z,3.19,46.2,3.19,0x66879b);
  for(let j=0;j<12;j++){
   function pos(k){
    const a=Math.PI*((j/6)+(k/11)),r=2.255+.066*square(k-6.6);
    return [x+Math.sin(a)*r,y+3.85*k,z+Math.cos(a)*r];
   }
   for(let k=0;k<12;k++)beam(pos(k),pos(k+1),.29,milk);
  }
  for(let i=0;i<3;i++)box(x,y+47+i*.842,z,7.28,.685,7.28,i===1?glass:ice);
  box(x,y+53,z,1.42,10,1.42,concrete);
  box(x,y+61,z,.51,11,.51,milk);
  box(x,y+66.86,z,.424,.603,.42,0xff5639,1);
 }
 if(city==='上海')pearl(sea?28:-16,166.2);
 if(city==='广州')tower(sea?25:-17.45,157.64);
 if(snow||key==='bjx'||key==='fhm'||sky){
  for(let j=0;j<22;j++){
   let peak=key==='lj'?range(31,75):range(17,33);
   const x=range(-160,160),z=range(528,614);
   for(let k=0;k<8;k++)box(x-.834*k,ground+peak*(k+.5)/8,z,(9-k)*7,peak/8+.1,(9-k)*6.5,snow&&k>4?ice:k>3?0x809b9e:0x789685);
  }
 }
 function pagoda(x,z){
  for(let j=0;j<5;j++){
   const w=6.39-j*.699;
   box(x,ground+j*3.12+1.6,z,w-.76,3.2,w-.76,0xab4b3c);
   for(const s of [-1,1])box(x+s*w*.295,ground+j*3.12+1.75,z-w*.5,.363,2,.36,0x553937);
   for(let k=0;k<3;k++)box(x,ground+j*3.12+2.5+k*.35,z,w+2.25-k*1.38,.39,w+2.25-k*1.38,0x3c5261);
  }
  box(x,ground+16.91,z,.262,2.867,.262,warning);
 }
 if(['fhm','wu2','bjx','cdt','whsky','jx','ha','ws','red','szu1','szu2'].includes(key))pagoda(sea?12.6:16.34,126);
 // Stations include a coloured fascia, tactile strip, luminous panels, seats
 // and a destination sign made of independent emissive vectors.
 function station(zEnd,arrive){
  const z0=zEnd-Math.max(22,length+3.78);
  const z1=zEnd+5.41,w=z1-z0,mid=(z0+z1)*.5;
  const near=1.581,span=4.302;
  const a=-near-span*.5;
  box(a,.603,mid,span,.788,w,0xabaca8);
  box(a-.022,.957,mid,span-.045,.086,w-.041,milk);
  box(-1.714,1.006,mid,.253,.015,w-.041,warning);
  top(-2.013,1.011,mid,.091,w-.064,accent);
  for(let z=z0+.6;z<z1;z+=.625){
   top(-1.716,1.019,z,.197,.056,0xdb8e24);
   if((z-z0)%2.5<.625)top(a-.229,1.010,z,span-.687,.037,0xc4c9c9);
  }
  if(!tram){
   box(-5.729,1.488,mid,.188,1.027,w,glass);
   box(-5.734,2.053,mid,.121,.137,w,milk);
  }
  const y=4.49;
  box(a-.035,y,mid,4.288,.226,w,milk);
  box(-1.72,y+.026,mid,.191,.225,w+.018,accent);
  box(-1.72,y-.114,mid,.122,.055,w,deep);
  box(-2.297,y-.133,mid,.182,.034,w-.334,0xfff7d4,1);
  box(-4.226,y-.133,mid,.193,.034,w-.334,0xfff7d4,1);
  for(let z=z0+2.4;z<z1-1;z+=8.125){
   box(-4.756,2.666,z,.348,3.42,.423,steel);
   box(-4.756,2.124,z,.356,.464,.437,accent);
   beam([-4.756,3.541,z],[-2.55,4.332,z],.152,concrete);
   box(-4.474,1.44,z+1.35,.599,.114,2.427,0xa96d4d);
   box(-4.655,1.221,z+1.35,.135,.449,2.231,dark);
   if(!tram)box(a-.53,ground*.5+.281,z,1.11,.58-ground,1.614,concrete);
  }
  const name=Array.from(arrive?card.dest:card.start);
  const h=Math.min(.564,3.62/name.length);
  const board=(z)=>{
   box(-3.703,3.7,z,4.013,.981,.172,deep);
   plate(-3.703,3.322,z-.091,3.997,.166,accent);
   for(let i=0;i<name.length;i++)glyph(name[i],-3.703+((name.length-1)*.5-i)*h,3.777,z-.098,h,0xfff4da);
  };
  board(zEnd+4.247);
  if(arrive)board(z0+.414);
  if(cq&&arrive){
   // Deep portal through an inhabited block, leaving a six-metre aperture.
   const u=z0+14.3;
   box(0,15.55,u,23.7,18.12,26.3,0xc0ac9e);
   for(const sign of [-1,1])box(sign*9.158,(ground+6.5)/2,u,5.382,6.5-ground,26.3,concrete);
   for(let i=0;i<6;i++)for(let j=-4;j<=4;j++){
    plate(j*2.547,8.566+i*2.81,u-13.18,1.917,1.758,glass);
    plate(j*2.547,8.566+i*2.81,u-13.191,.107,1.758,milk);
   }
   box(0,6.197,u,12.56,.503,26.3,steel);
   for(let j=-1;j<=1;j++)box(j*3.18,5.905,u,.189,.102,25.977,0xfff5de,1);
  }
 }
 station(0,false);
 station(420,true);
 // Railway drive exercise. Signs denote the measured distance to the stop target.
 for(const m of [300,200,100,50,20,10,0]){
  const z=420-m,x=2.1,y=m?2.296:2.548;
  const w=m===0?.848:m>=100?.989:.789;
  const color=m===0?0xbc3632:m<=50?0xdc8e1c:0x2f607a;
  box(x,(y-.307+ground)/2,z,.092,y-.307-ground,.092,steel);
  box(x,y,z,w,.784,.088,milk);
  plate(x,y,z-.054,w-.071,.71,color);
  if(m)digits(m,x,y,z-.065,.436,0xffffff);
  else glyph('停',x,y,z-.065,.608,0xffffff);
 }
 function signal(x,z,go){
  box(x,(ground+2.31)*.5,z,.137,2.31-ground,.162,steel);
  box(x,2.67,z,.449,1.064,.319,deep);
  for(const i of [-1,1]){
   const active=go?i<0:i>0;
   plate(x,2.66+i*.224,z-.176,.268,.245,active?(go?0x67ffa4:0xff503d):0x5b6064,active?1:0);
   box(x,2.834+i*.224,z-.25,.329,.063,.303,dark);
  }
 }
 signal(-2.216,9,true);
 signal(-2.318,145.4,true);
 signal(-2.282,270.6,true);
 signal(-2.232,429.6,false);
 for(const s of [-1,1]){
  // Two gold stop alignment chevrons, visible outside either window.
  for(let i=-1;i<=1;i+=2)beam([s*2.03,1.342+i*.235,420.13],[s*1.72,1.342,420.13],.073,0xffd474,1);
 }
 return data.slice(0,ptr);
};
})();
