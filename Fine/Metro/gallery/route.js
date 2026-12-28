/* Metro · static cab scenery in metres. The lead coupler starts at 0; stop board at +420.
   Includes its own rails. +z is ahead, -x is to the driver’s right. */
(() => {
'use strict';
// Rasterized wayfinding characters, 20px Noto Sans CJK SC. No fonts or servers at runtime.
const han={"环":"00000000srv7srv7o1c0o1c0o1e0o1e0s3v1sjv3ohv3opf7ote6obe0o3e0u3e0c0e000e000e00000","球":"000000c1s3c3s3c2opv7opv7o1c0o1c2src6srt3oht3o1u1o1v1ohv1ovd3uvc7s8c600f000700000","度":"000000300030ovv7ovv7ooo0ovv7ovv7ooo0oov0oov0o000ouv3ouv3sso1sov0cuv3evv786g30000","假":"0000g100gvv7gvv7of36oe36suv7suv7ue00ses7ouv7oud3oec3our3our1oeo1oes3oef7oc240000","区":"00000000svv7svv7s000s4o1seo0sss0sof0sg70sgf0sov0sus1sfo1s6g1s000svv7svv700000000","苹":"000007c0svv7svv707c00280ovv3ovv3ghh1gjp10jp00jp0svv7svv70g100g100g100g100g100000","果":"00000000gvv1gvv1ghh1gvv1gvv1ghh1gvv1gvv10g10svv7svv70sf00vv0onp3shh7sg160g100000","园":"00000000svv7svv7s007suf7suf7s007svv7svv7sc37sc37ser7s7v7s3u7s007svv7svv7c0070000","西":"00000000svv7svv70c600c60ovv7ovv7oc67oc67oe67o7u7o3u7o007o007o007ovv7ovv7o0030000","直":"00000g10svv7svv70o10gvv1gvv1g1g1gvv1gvv1g1g1gvv1gvv1gvv1gvv1g1g1svv7svv700000000","门":"0000g000otv7gvv703078107s007s007s007s007s007s007s007s007s007s007s007s0s7s0o30000","行":"00000300gjv7ohv7s100s200c7000700grv7opv7s1g1u1g1s1g1g1g1g1g1g1g1g1o1g1u1g1u00000","张":"00000000sn32sn370mj30mr1onv0onb0oov7oov7sgr0snr0snr10nj10nj30nf30jf7sj76oh000000","郭":"0000030003u7svv7svf7ove7ove3ooe3ovu3ove3ofe7sve60ee60vf6svv7s7u307e0o7e0g3c00000","庄":"00000g300g300030ovv7ovv7o020o070o070ouv3ouv3o070o070o070s070s070cvv7cvv780000000","善":"000002s006c0ovv3ovv3gvv1gvv10g10svv7ovv3gjp1svv7svv7gvv1gvv1g1g1gvv1gvv1g1g10000","各":"00000c000e000uv10vv1o7s0sfe0os700s700vv1sfu7s3g7gvv1gvv1g3o1g3o1gvv1gvv103o10000","新":"0000030203s7svu3sv60oc60oc60svu7svv70363sv63sv630363of73cr73cr330333g333g1030000","宫":"00000g100o10svv7svv7s007svv70vv003o003o00vv00vv00000gvv3gvv3g1g3gvv3gvv3g1g10000","牡":"000003s0c3s0c3s0c3s0sfs0sfs0cjv74jv703s00fs0sfs0s7s043s003s003s00rvf0rvf03000000","丹":"00000000gvv1gvv1g3g1grh1grj1g3j1g3g1svv7svv7g1g1g1g1g1g1o1g1o0g1s0g1c0v180u00000","富":"00000g10svv7svv7c006cvv68vv20000gvv0g3o0gvv00000ovv3ovv3oph3ovv3og13ovv3ovv30000","锦":"0000o0c0o0c0snv7snv7egv7snv7on17ghv7ghv3g1c0svv7svv7ghd6ghd6gvd6gnt7ohd3g0c00000","路":"00000060sf60sfu3ccv3csn3svn1svt103s083u1cvn7cv37cjv7c3v3cf33sf33ufv3s0v300330000","莘":"000006c0svv7svv70mc00o10ovv3ovv306s006c006c0svv7svv70g10ovv3ovv30g100g100g100000","浦":"000080e1o1e3gvv70uv700e000e0ssv7stv7gce60sv70sv7gde6gtv7otv7oce6sce7ccu70cm30000","东":"00000o000o100s00svv7svv706000730g330ovv3gvv3003001j003r1g3j3o1j3o137ss360o100000","1":"0000000000000g300s300s300g300g300g300g300g300g300g300g300g300uv00uv0000000000000","号":"00000000gvv1gvv1g1g1gvv1gvv100000000svv7svv707000vv1gvv100o100o100o00gv00gf00000","2":"0000000000000o300u700ee000e000e000e000e000700g700g300o100s000uv00uv0000000000000","航":"000003c0g3c0ofs0ovv7osv7od00ofv3odv3sfj3ufj3ocj3odj3cfj3ccj7ccjfcsjfcv1f4m170000","站":"0000g1c0g3c003c0sfc0sfs700s7c6c086c0o6c0omv7omv7om16on16gv16sv16shv70gv70g160000","楼":"0000g1c2ghd7ghd3gpv7svv7s3v1ghv3ord7orc6o760svv7spv7uhj1khr1ghv1g1v3gtn7gp020000","蟠":"0000g1g3gpv3ghd2snd3s7f3svv7svv7s7v3snf7svd6snv7ghv7gnd6glv7svv7uvv74kv70g160000","祥":"0000g013o133g133s7j1svv70rv703c0g3c0ohv7ojv7s7c0s7c0kpv7gpv7g1c0g1c0g1c0g1c00000","花":"000006c006c0svv7svv706c0064007700773g3v3o3v1s3f0sr700r70037e037603v703u703000000","桥":"0000g103ghv3ghv0g1e0s760svv7gpv7o3j3on33ov17srj7s1j1m1j1k1j1ghj1ghh1gph1gpg10000","迪":"000000608060s160opv30tv30s630s63stv3stv3gt63gt63gt63gtv3gpv3g100s700cuv7cov70000","士":"00000g100g100g100g100g100g10svv7svv70g100g100g100g100g100g100g10ovv3ovv300000000","尼":"00000000gvv3gvv3g1g3g1g3gvv3gvv3g100gd00gdo1otu1otf0os10oc06os07ssv7cov380000000","封":"000003030303sv03sv0303v703v7svg3sv0303630363sve3svc3030303030v03uvg3s7s300s10000","浜":"000000g1o1v3grv00r100o00cov7spv7opg1gog10og10og1gvvfovv7oh00ogh1soh3cs0708020000","桂":"0000g1c0g1c0ghv7shv7s7c0g1c0opv7orv7o300o7c0s7c0spv7mpv7k1c0g1c0gtvfgtvfg1000000","广":"00000g300g300030ovv7ovv7o100o100o100o100o100o100o100o000o000s000s000c00080000000","州":"0000000003370337033703378337cff7cfv7cvr7crr74b37g337g337g137o137s037s03700020000","塱":"0000030007u7ovu7oou7ovu7oo67ovu7ocu7oc37svj3s9h30g10ovv3ovv30g10svv7svv700000000","海":"00000g00op10orv70tv70c000uv3csv3sp63ooc30uvf0uvfgp63gtc3otv7osv7s0g3c0s100s00000","傍":"0000016003e0gvv7gtv7ohh1otv7stv7ud46sde6otv7otv7o130ohv3ohv3op13ot13ovs3g5s10000","机":"0000g300g3v1g3v1g3j1sfj1sfj1g3j1g3j1o7j1o7j1ofj1svj1ujh1kjhdkjhdgrhdgvgfgb070000","场":"0000g100gpv1gpv1g1s0g1e0s770svv7gpv7g1r6g1r6ghp6grd6ovc6sf67s0774g330op30go10000","北":"000004600e600e600e600e67sfm7sfu30eu00e600e600e600e60of6esf6ece660eu70eu700000000","滘":"00000000osv7ovv7glr60sp70c02csv3ssv3o0600uv7guv7g100opv3oov3so03cov3cov308010000","口":"000000000000ovv3ovv3o003o003o003o003o003o003o003o003o003o003ovv3ovv3o003o0030000","黄":"000006c0ovv3ovv306c006c0svv7svv7gvv1gvv3ghh3gpj3gvv3ghh3gvv3gvv10fs1s3o7o0030000","埔":"0000g0c1g1c7g1c6gtvfgtvfs3c0srv7gpv7gpc6gpv7grv7gvc6srv7spv7coc60oc60os70oc30000","港":"00008gh1ohp1ovv70tv70gp10gp1cuvfsvvfgoh10sv30uvfgvp7gnv1ohv0og16sg16sgv780v30000","冼":"000008e08oe0sse0otv7gtv70ee006e000e00sv7gvv7ghp0ohp0ogp0sop4cooc8soc0fo706o70000","村":"000003g303g303g303g3svvfsvvfg3g3g3g3o7j3ofn3ofm3sfu3e3k343g303g303g303s303s10000","万":"00000000svv7svv70e000e000e000e000uv30uv106g107g107g103g1g3g1o1g1s1o1s0v0c0v00000","顷":"00000000oov7oov7o0c0o0c0onv7onv7og16ogd6ogd6ogd6okd6ond6snd2s1u180n30o370o040000","沙":"00000000o060o360g3600om30o63cs67sd66od660e63046303m3g3o1g1s0o1f0ss708u100c000000","罗":"00000000ovv3ovv3oc63oc63ovv3ovv30s000uv1gvv1o3o1oes00se00o700s30gv10o700o1000000","湖":"00000000oos7ops7gpc60uf60uv7sos7soc6goc60uf60uv7g7v7o7f6ouf6ouf6s666c4m700230000","红":"00000100g300ghv7ohv7o4s0ses0u7s0s3s0k3s0o1s0s7s0s7s0s1s000s007s0svv7spv700000000","岭":"0000g1c0g1c0g1u0k5u0s5j1slj3stf7stc6s580slv3slv3s5g1s5o1s7r0s7v0c6s000o100g00000","南":"00000g100g10svv7svv70g10ovv3ovv3oc63oc63oc63ouf3ouf3og13ouf3ouf3og13ogp3o0o10000","碧":"000000o0sfv3sfv70337sfv7ofv70337sfv7sfv3svv7svv70700gvv1ovv3s3g3cvv30vv303g10000","头":"000000300370gf300e300030o130o33007300230svv7svv70g100o100se00es1o7g7s30780000000","荃":"000007c0svv7svv707c00id00o300uf0gfu1s3o7svv70vv00g10gvv1gvv10g10svv7svv700000000","灣":"00000421s661srv7gfg30cf70uv7c2g4scv5ovt705v00sv3g003otv3oc00ouv7s007c0s380s30000","中":"00000g100g100g10ovv7ovv7og17og17og17og17og17ovv7ovv7og170g100g100g100g100g100000","環":"00000ov3srv7urq6oov7oov7o000osv7s100spv3oov3oo03oov3ogv3orr7uvp3cgn70o770g000000","黃":"000006c0ovv3ovv306c00uf00uf0svv7svv7gvv1gvv1ghh1gvv1gph1gvv1gvv107s1s3o7s0030000","調":"0000g000ghv7ghv7snc6unu60gu6sjc6sjv6sjv7sj060ov6svu6svi6cuu6cuu6sv06sfg7c8g30000","景":"00000000gvv1g1g1gvv1g1g1gvv10o10svv7svv70vv0gvv1g1g1gvv1gvv10j90ojt1sth78s120000","嶺":"00000g10og13ovv3ovv300v703v7g7o0ovv7sr3743v70237sf37ofv70e37o7v7g3630n7700160000","韦":"00000g100g10ovv3ovv30g100g10gvv3gvv30g100g10svv7svv70g160g170gp30gp30g100g100000","家":"00000g100g10svv7svv7c006svv60vv00ug1gvp1ort18sv0gfv0srr08sr1gfj3s337ss360o100000","碾":"00000000snv7snv7oh06ogv7ogv7ogc3svv7svv7uuc3suv7suv7oum5oum7ovm3ofu7ocv600300000","科":"000006g1sfi1s3n1g1u1g1k1sfg1svh1gjj1o7n1o7i1sfg7s5u7upv7khn1g1g1g1g1g1g1g1g10000","学":"00000hh1gjh1gjr1svv7svv7c006c0060vv00vv000700g30svv7svv70g100g100g100u100u000000","城":"0000g0o3o0o7o0o6osv7osv7sfo0sfo0osv6osv6ocu7ocu3odq3ofr1svr5surd06sd06e702670000","双":"000000000000sfv7sfv70c370c33ce73se63o7m3g7u107u107s1gfs0gvu1odv1sgn7cg370g020000","流":"00008060s1e0gvv70tv70gj14gh3ssv3stv7gs060om10pm10rm1grm1opm1otmdscmdcem784070000","成":"000000n000v30073ovv7ovv7o070o063ovm3ovm3osu1osu1osu0oss0sfe6sev6cgv7cor78gg30000","都":"000003000jv7svv7svf60re70ve3svf3svv307u3ove7sve6soe6ove6ove6oou7ovu3ove0oge00000","医":"00000000svv7svv7sc00ss00suv3suv3s670s070svv3svv3sgf0sov0suo1s601svv7svv700000000","院":"000000c0s7c0svv7cvv7cr06cr06sjv3cjv3c300cuv7cuv7c7r1s3r1s3r1cgr5copdcso7ccg70000","火":"000000000g100g100g100g10gh17gp13oph3ooh1ooh10o300s700e700ee0g7s1s3o7s1g780000000","车":"00000s000s000c00svv7svv707000330g330ovv3gvv3003000300030svv7svv70030003000300000","天":"000000000000ovv3ovv30g100g100g10svv7svv70o300o300s700ee00fu0g7s1s3o7s1g780020000","府":"00000g300g30ovv7ovv7o801oog3osg3ocv7oev7ofg3ofj3oen3ocm3scm3scg3ccg3ccs1ccs10000","璧":"000000o0ofv7ofv7of63ov63o0v7svo7sdv7sdv7gfo0ovv3ovv70g10gvv3gvv10gp1uvv7svv70000","山":"00000g100g100g100g10og13og13og13og13og13og13og13og13og13og13ovv3ovv3000300030000","朝":"0000030003u7svu7sv660366sv66svu7svu7sv66co66svu7svu70376sv36sv360j370jp70jh30000","兰":"000002o007o006s006c0svv7svv70000000000000000ovv1ovv1000000000000svv7svv700000000","王":"00000000ovv3ovv30g100g100g100g100g10ovv3ovv30g100g100g100g100g10svv7svv700000000","萧":"000007s0svv7svv707s0gvv1ovv30gh3svv70gh3ovv3gvv1gh13gt73ond3omd3ont3si138g130000","国":"00000000svv7svv7s007svf7svf7sg17sg17suf7suf7sgd7sgd7svv7svv7s007svv7svv7s0070000","际":"00000000snv3snv3c600c700c300crv7crv7c6c0c6c0cmd3cmd3svd6crc6csc6c8c6c0f0c0f00000","湘":"00000o00ops7ops70oc60uf6cuv7sos7osc60sd60sf60uv7ous7ovc6orc6sqc6sos7cos78oc60000","永":"000004000u100s700070gv30gv100g330gj7snr3snv00nf00jf0gjt0ohp1shh7sg178u120s000000","盛":"000000r000r1ovv7ovv7o071ofm1ofu1ocu4scv6cvv7c6h3gvv1gvv1gdm1gdm1gdm1svv7svv70000","佛":"000001900jr0gjr0gvv7otv7ohr6shr6utv7stv7onr0ovv7ovv7ohp6ohp6opp7opo7ovo0g5o00000","祖":"0000g100ghv3gjv3sn13sn130m130nv3gjv3oj13sn13uvv3klv3gh13gh13gh13gtvfgtvfg1000000","河":"00008000svvfovvf010300034s73ss73sd63gc630c630t73gv73gd03o903o003s003c0u380s10000","十":"00000g100g100g100g100g100g100g10svv7svv70g100g100g100g100g100g100g100g100g100000","一":"000000000000000000000000000000000000svv7svv7000000000000000000000000000000000000","风":"00000000gvv1gvv1g1g1g1m1g7m1gfm1gtj1opj1ohj1ohj1opn1osn1oeu5s6ufs64fc007c0060000","公":"0000000006c006c007s003o1g3g3ohg7so17oo020s000e800es007o0g3o1ovv3ovv3g00700000000","司":"00000000svv3svv300030003ov73ov730003gv33ov33o133o133o133ov33ov33o10300s300o10000","八":"00000000000006e006e006e006c006c007c007s003s003o0g3o1g1o1o1g3o1g3s007c00600000000","卦":"000007c007c0svd0svd007c007s0svt1svt302s707c6svd6svd007c007c0ovd0svd0s7c000c00000","洲":"00000000oo06spc6gpc60oc60oc6cut6svv7ouv70uv70re7gpc6opc6osc6occ6scc6cec604060000","大":"00000g100g100g100g100g10svv7svv70o300o300s700s700ee00ee007s0g3o3s3g7s00780020000","药":"000006c0svv7svv706c0g160g170o5v7ouv7sn17sj17g177o567sfe7s7c30003of03sfs3c0o10000","草":"000006c0svv7svv706c006c0gvv1gvv1gvv1gvv1g1g1gvv1gvv10g10svv7svv70g100g100g100000","滩":"000000c0s0s3o1c3gv730uv70ov7co73sr73ouu70su70s63gsu7osu7ou73sn73c3u7c2u700600000","常":"00000hh0gjp1gjp1svv7svv7cuf6cvv603o00vv00vv00g10ovv3ovv3ohh3ohh3oht3ohp10g100000","宁":"00000g100g100g10svv7svv7s007o0030000svv7svv70g100g100g100g100g100g100u100u000000","沽":"000000e0o1e0o3e003e00svf0svfs0e0s1e0o1e000e00ov70rv70r07gr07op07oov7oov70o030000","刘":"00000302030707c7svd7svd70sc78cc7scc7odc7gfc707c707c70fc7gv07gp07sp07s0o780o30000","木":"00000g100g100g100g100g10svv7svv70o300s700uf00nt00np0gjp3shh7ug17cg160g100g100000","渎":"000000e0o0e0opv7gpv300e00sv7csv7spc6god30cd0goc0gtv7ovv7o0n0ogr1soj3cs070c020000","钟":"0000g0s0o1s0ofs0sfs0egv7snv7ont6ght6ght6svt6svv7ghv7ght6gds0gfs0g7s0o1s0g0s00000","街":"0000gh10ohh7osn7cs70ch10gh10ovv7ovv7sh13uh13st73ov73oh13oh13ot73ovf3ofo3o0o10000","工":"000000000000ovv3ovv30o100g100g100g100g100g100g100g100g100g10svv7svv7000000000000","业":"00000c600c600c600c608c62sc67oc67oc63odm3gfu1gfu1gfu00c600c600ee0svv7svv700000000","龙":"00000c400cs00co10cg0svv7svv70e700e7306n306n107v103v0g3f0gj76sp76ssv7c8u700000000","虎":"00000g100gv10gv30g10ovv7ovv7ogt7ovv2ou16ogv7o0v3osf0osf0occ0scc6sec6c7s7c3s30000","光":"00000g10ghh3ohh3ghh1gjp10jp00g10svv7svv70e600660066006600766g366o3e6s1u7c0s30000","达":"00000060s060o060o160gsv70sv70060s170s1f0g1v0ghr1gph3gt07od02s700cvv7cov700000000","三":"000000000000ovv3ovv30000000000000000gvv1gvv100000000000000000000svv7svv700000000","马":"00000000ovv0ovv000o003o003o0g3o0g3o0gvv7gvv700070007svf7svf3000300g300u300u10000","青":"00000g10ovv3ovv3gvv1gvv10g10svv7svv70vv1gvv1g3g1gvv1g3o1g3o1gvv1g3o1g3u1g1u00000","岛":"00000o100o10gvv1gvv1g5o1gtt0ght0g100gvv7gvv700068c46oc66oc67ov77ov7300u300o10000","福":"0000g000oov7gpv7ghv3snv3sn130j130jv3gjv3ovv7svv7utc6kpv7gpv7gpc6gpv7gpv7gp060000","泽":"00000000osv3otv3ghp10gv000f0cgv0suv7ovk700600sv3gtv3g160ovv7ouv7s060c06000600000","尖":"00000g100g10gjp0ghp1ohh3og17sg178g120g100g10svv7svv70o300s700ee0o7s1s3o7o0030000","坪":"0000g000opv7opv7o1c0ohc2src7src3ohd3ohd3o1c0otvfotvfo3c0s3c0s0c000c000c000c00000","白":"00000o100o100o10ovv3ovv3o1g3o0g3o0g3o1g3ovv3ovv3o0g3o0g3o0g3o1g3ovv3ovv3o0g30000","塔":"0000ggh1ohh1otv7otv7ohl1s3f0s3v0opr3ovh7otv7o1v0o100orv3srv3sp030ov30ov30o030000","伊":"000003000vv3grv3g173o173o173stv7utv7s173g173gtv3gtv3g133gh30gh10gp10gt00gd000000","利":"000008020v07sf47s36703670367sv67sv67g367g767of67ov67sr67e3074307030703o703o30000","健":"0000g180gvu3ovv3ooo2ocvfscv7seu3uuv3suo0oou3oqu7ouo0ouv7oev7oso0ou90onv7o2u70000","康":"000000300030ovv7ovv7osv1ouv3o033ovv7ouv7ouv3ouv3o673oen3ssv1cuv1c7j7ep374o300000","谷":"0000004006e007s1ojo3shh7oo330s700ee0g7s1s3o7svv7cvv303o003o003o00vv00vv003o00000","高":"00000g100g10svv7svv70vv0gvv1g3o1gvv10vv0ovv3svv7s007suf7suf7suf7suf7s6o380g10000","霞":"00000000ovv3gvv1svv7co16cnt6cg16gnt1ovv3os03os03ovv3o000ofv3o0m3ovu1ovv7o0360000","姑":"0000g0s0o0s0o0s0o0s0svv7svv7o6s0s6s0c6s0c6s0snv7sjv7oj17gj17on17snv7sgv7cg160000","娘":"0000g1c0o1c0ohv3ogv3sn13snv3omv3om13sm13cnv3cjv3sjd2ojt7gjp3ovl3sun7co774o000000","芳":"000006c006c0svv7svv706c00md00g10svv7svv70e000uv10uv106g107g1g3o1o3o1s1v0c0v00000","泉":"00000g100o10gvv1gvv1gvv1gvv1g1g1gvv1gvv10g13snj3snv10nf0gjv0oht1shp7cu170s000000","桐":"0000g100gpv7gpv7gp06uvu6uvv7op06ors6oru6ovm6svm6spm6mpu6kpu6gp26gp06gpg7gpg30000","瓯":"00000000svv7svv7c060co60sdu3cfu3cf63c6e3cee3cfu3cfu3sru3s963c07fsvvfsvff00160000","道":"00000gg1cgp1ssv7otv7g0600ov30ov3sp03spv3gpg3gpg3gpv3gp03gpv3gpv3sf00cuv74ov70000","堰":"0000g000otv7otv7odu3sfu7sfu7od67odu7odc0otv7ovv7ofu1sfu1ssv34c730sv70sv700000000","方":"00000g100g300g30svv7svv70e000e000e000uv30uv106g106g107g103g1g3o1o1o1sgv080f00000","夏":"00000000svv7svv70o10gvv1g1g1gvv1g1g1gvv1g1g1gvv10uf0gvv0sfu08sf00uf0svv7s1g70000","墅":"000000u3svu7crg3svs1crs1crv7svv7ovo6svo603o0svu0svu00g10gvv3gvv30g10svv7svv70000","森":"00000g100g10ovv3ovv30uf00nt0ojp7sg170jp003o0sfv7svv7g3u1ofv3svv7crpe4jp403o00000","林":"000003o003o003o003o0svv7svv7g3s1g7s1ofu1ofu3ofv3s3r7ejr64jp60jo003o003o003o00000","窝":"00000g10svv7svv7c446s7u7s3o7ovv70vv00vv00vv00g10ovv3ovv3oo33ou73ofc3o2o3o0g30000","徐":"00000140g3e0o1f0sgv0cpp3gvh7gtv7ohv1s1e0u1e0stv7gtv7g1e0gpe3gte7gde6gdf2g1700000","平":"00000000ovv3ovv30g10ghh1gjp10jp10jp00g10svv7svv70g100g100g100g100g100g100g100000","潮":"00008o00soo7ovr7guv60oo64ur7sur7o6r6gur606r7gur7otr6ooc6ouf6suf6coc6cou78o430000","振":"0000g100gpv7gpv7gp00sru7sru3gp00gpv7grv7sru0urm7spm7gpm3gp63gtu3otu6sdf6s8200000","兴":"000008000s07co07soh3ooh3ohh1gho1g1s00000svv7svv7000007c007s0g3o3s1g3s00780020000","金":"00000g100o300o300uf00fu0o7s3svv7cvv60g100g10ovv3ovv30jp10jp00jd0svv7svv700000000","华":"000006200773g3v7o3v1srf0sr70037603v703u301000g100g10svv7svv70g100g100g100g100000","秦":"00000g10ovv3ovv30o00gvv1gvv10c00svv7svv7gvv1ovn7sg17svv7gvv10uf0gnt1ojh3gg110000","塘":"0000g0c0o0c0oov7oov7ooc0svv3svv3oov7oov7oov3ocv3ofc0ofv3sfv3sc330ev306v300120000","研":"00000000snv7snv7o1n3o0n3o0n3o0n3s7n3snvfumvfs6j3s6j3o6j3o6j3o7j3onj3ogh30gg30000","特":"000003c003c0sjv7sjv7s7c0s7c0crv74rv743g3gvv7svv7s3h3sjj303j303m303g303s103s10000","洼":"000000e0o1e0grv30pv300e000e0ssv7stv7g00000e000e00vv7gvv7g1e0o1e0ouv7ouv700000000","九":"00000c000c000c000c000c00svv0svv00es00es00es006s006s007s003s4g3sco1ses0s7c0o70000","联":"00000000sf33sfn3c6m1cmv7snv7s7c0c6c0c6c0snv7snv7c6s0ces0svu1sfn14mn70u370m160000","圩":"0000g100ghv7ghv7g1s0s7s0s7s0g1s0gpvfgpvfg1s0g1s0g7s0o7s0u3s0s0s000s000f000e00000","象":"00000e000u300v70o370svv3ovv3ghh3gvv3gvv1ovg3spt10uv0ojv0osn10fn3s777os360s100000","峰":"0000g160g1u3g1v3slj3stv1slu0s5u1stv7stf7slv3slv3s5c0slv3s7v3snv7suv700c000c00000","江":"00000000o100ovv7grv700e000e0c0e0s1e0o1e000e000e003e003e0g3e0o1e0otvfssvf00000000","岩":"00000g10og13og13ovv3ovv300000000svv7svv70e000700gvv3ovv3s703c7030vv30vv303030000","内":"00000g100g100g10ovv7ovv7og17og17oo17oo37oo77ose7oes7o7s7o287o007o007o0s3o0o30000","镇":"0000g0s0ohv7ovv7s7c0e0e0snv3on13ghv3gh13snv3sn13ghv3gh13gtv7gvv7g7n3op37gg060000","麻":"000000300g30ovv7ovv7o8g0osg1osg1ovv7ovv7oso1out3sut3svv7svmfstj5csg1esg108g10000","丘":"000000g00gv0gvv1gv30g300g300g300gvv3gvv3g3s0g3s0g3s0g3s0g3s0g3s0svv7svv700000000","昌":"00000000gvv1gvv1gvv1gvv1g3o1gvv1gvv10000ovv3ovv3o003ovv3ovv3o003ovv3ovv3o0030000","莞":"000006c0svv7svv70md00g10svv7svv7c007cvv60vv00000svv7svv70e600662g766s3u7s0s70000","石":"000000000000svv7svv70e000e0006000700gvv3gvv3o303s303c303030303030vv30vv303030000","埠":"0000g1e0gpv3gpv3gp03svv3svv3gp00gpv7gpv7gp07gpv7gvv3o7c0uvvfcsv700c000c000c00000","部":"0000030007s7svt7svd6ooc7opc3gdc3svt3svd300c600c6ovd6ovd6ood6oot7ovt3ovd0ogd00000","汽":"00000g10op10orv70tvf0e000uv3sgv3s100osv30sv301g3g3g3g3g3g1g3o107s00fs00f00060000","窦":"00000g10svv7cee6sfu7ohh7gvv10vv1ovv3svv70733ge33o330svv7svv70s70gvu3s7o7o0020000","官":"00000g100g10svv7svv7c006gvv1gvv1g3o1gvv1gvv1g300g300gvv1gvv1g3g1gvv1gvv1g3g10000","小":"00000g100g100g100g100g10ghp1ghh1ohh3ohh3oh17sg17sg16cg1e8g160g100g100u100u000000","孟":"000000000vv00vv000f00g30svv7svv30g100u100s100000ovv3ovv3od63od63svv7svv700000000","杨":"0000g100gpv3gpv3o1s1s7e0sj70opv7orv7o7r6onr6sjp6spd6utc6k966g177gh37gpp3gpo10000","湾":"00000060s0e0osv7otv7gsr30cr6c6r6s0p0osv38sv3gov3opv3ot00osv7ssv7s003c0s300o30000","哈":"0000004000e0s3u0s3v0c3j1cjj3cvv7cvv7c300c300cjv3sjv3sjh3cgh3cgh30gv30gv30g130000","尔":"0000060007000300gvv7ovv7oh17sg13cgh38jh0gjp1gjh1ohh3oh13sg178g160g100u100u000000","滨":"00000060o0e0otv7gtv70cg70sv3sof0sp00gov30ov7goo0gpo0ovv7ouv7sgh1csh3cu0704020000","疆":"00000000svv7snv70mv3snd3snv3cgd3cgv3svv7s700omv3snd3omv3ond3unv30700ovv7gpv70000","启":"00000g100g100g30gvv3gvv3g103g103gvv3gvv3g100ovv3ovv3o603o603o603suv3cuv386030000","连":"00008030s030otv7gtv70od00oc0stv3stv3g1c0g1c0gtv7gtv7g1c0g1c0o3c0sfc4euv74ov70000","之":"00000g000o100g300g30ovv3ovv300o100s000e000700g300o100u00gf00of00suv7cov700000000","韵":"0000g160g160sf60sfv7o6v7om36sv16uv6600e6sfc6sf06cco7sfu7sv77cc17sf03sfs3c0s10000","陈":"00000070s770svv7cvv7cj30cjd0cjd0crd0cvv7cuv7c6c0cmc2svd3src7csc6ccc6c8f0c0600000","营":"000007c0svv7svv706c0ovv7svv7c006cvv60vv003o00vv00uf0gvv1gvv1g1g1gvv1gvv1g1g10000","岗":"00000g10og13og13ovv3ovv30000ovv3ovv3o0c3o6e3ou73oo33oo73ouf3ofc3o603o0s3o0s30000","屯":"00000g100g100g10svv7svv70g10ogh3ogh3ogh3ogh3ovv3ovv30g100g160g160gv700v300000000","碑":"000000c0sfc0svv7ohv7ogd6ogv7ogv7ond6snv7smv7u6m1u6j1suv7ouvfo7g1o7g1o0g100g10000","停":"000003600vv7gvv7g100opv3sov3sov3uov3s000ouv7ouv7o606osv7oov1o0e0o0e0ogf0og700000","香":"000000u0gvv1gv300g10svv7svv70uf00nt0ojp3shh7svv7gvv1g3o1gvv1gvv1gvv1gvv103g10000","厦":"00000000ovv7ovv7ouv3ovv7o070osv1osv1osv1osv1ocg1osv1oo30suv1cvt0cgf0evv74fo70000","深":"00008000stv7otv70c060sp60op1ssg3sd63g0600sv7gsv7g1v0ohv1oov3ss67ce67c46200600000","圳":"0000g100gh16ghd6ghd6ghd6snd6snd6ghd6ghd6ghd6ghd6gtd6gvd6svc6soc64s060s0608060000","上":"00000o000o100o100o100o100o100ov30ov30o100o100o100o100o100o100o10svv7svv700000000","重":"000000u1ovv1gv10svv7svv70g10gvv1gvv1gvv1ghh1gph1gvv10g10ovv3ovv3svv7svv700000000","庆":"00000g100g30ovv7ovv7o000o070o070o070ouv7ouv7o070ogf0sgf0sot0cso1cug7ef0702020000","武":"000000e1ovu3ove700e600e0svv7svv704e0oec0oud0oud0oec0oes0oes4our6svr7sfg7c0g30000","汉":"00000000otv7gvv70p030o130g13sg13shh3ghj100r101v003u0g3e0g1v0ohv1ssh7ss0704000000","温":"00000000opv3orv30p030ov30ov3co03spv3opv300000sv7gtv7gdb7odb7ocb7suv78uvf00000000","波":"000000e0o1e0o3e0gtv70sv70ce7sce2otv3gsv30sj3gdj1gdv1gdu0odu0oeu1suv7cvj70g020000","杭":"0000g160g1e0g1c0gpv7svv7s700g100ojv1onv1onj1snj1ulj1khh1ghh5gphdgpgdgtgfgd070000","长":"0000030003o103s103f00r700j100300svv7svv703300370037003e003s00vp3gvh7gf0701000000","津":"00000060o060ovv3grv300630uv7cuv7s163osv30sv30sv3gtv7g160ovv7ouv7s060c06000600000","京":"00000g100g10svv7svv70000gvv1gvv1g1g1g1g1gvv1gvv10g10ghh0gjp1ohh3sg13cu170s000000","济":"00000060o060ovv7gvv70oh10gr1s0v0o1v1guv70ug70gh1ghh1ghh1oph1oog1ssg1ceg104g10000","電":"0000gvv1ovv30g10svv7svv7cnt6cg16gnt10000gvv1gvv1gph1gvv1gvv1gvv7gh160gv700v30000","車":"00000g100g10svv7svv70g10gvv1gvv1gvv1gvv1ghh1gvv1gvv10g10svv7svv70g100g100g100000","茶":"000007s007s0svv7svv70nt00o300s700fu1snp7sh17gvv1gvv10g100nt0gjp1ohh3os130s100000","餐":"000003000vv3g7u3ofm1ccu1k7v3gj73st70cfu1snt7svv70vv00vv00vv103v30vv1gvp303010000","廳":"00000g10ovv7ovv7o000ovv7oru7ouo0oqu7oua7ouu7sv00sov7svu7cqo2cvv6cqf7uvf74os10000","安":"00000o100o10svv7svv7s007so070s000s00svv7svv707s007e0gv700s700sv0gvu3s7o7o0030000","藥":"000006c0svv7svv70md0ggh1osn1svv6stv3gdm3ovn7svv70i10svv7svv70vf0ont3shh78g120000","房":"00000g100g10ovv3ovv3o003ovv3ovv3o030o070ouv7ouv7oo10oov3sov3ssg3ceg3e7u1c2s00000","雲":"00000000ovv3ovv1svv7svv7cg16cnt6cg16gnt10g10gvv1gvv1svv7svv707s0gvv1gvv3g1010000","銀":"00000300g3v7o7v7su36ssv7s7v7o736g136sfv7sfv7g5r2sfr7s7r3o7j1ofr3svf7shf60g100000","風":"00000000ovv3ovv3o1k3ovv3ovj3ohh3ovv3ovv3omt3omt3ouv3ouv3ogd3ooffsvffcvofc0060000","酒":"00008000svv7ovv7g0r000r00sv7ssv7sdb6ocb60sp70sp7gd06otv7osv7oc06ssv7csv70c060000","店":"00000g300030ovv7ovv7o000o030o030o0v7o0v7o030o030ouv3ouv3s603s603cuv3euv306030000","開":"00000000sfv7sfv7sc77sfv7sc77sfv7sfu7suf7suf7sc67sc67svv7svv7sc67se67s6u7s2m30000","業":"0000gc61gdm3gdm1svv7svv706c0ovv3ovv30g10gvv1gvv30g10svv7svv70uv0ont7shh78g120000","商":"00000g100g30svv7svv706c00ec0ovv3ovv3oc63oee3o7s3ovv3ouf3o6c3ouf3ou73o0o3o0o10000","園":"00000000svv7svv7cg16cuf6cg16cvv6c006cuf6c6c6cuf6cor6cuf6sjt7cg06svv7svv7c0060000","書":"00000g10gvv10gh1svv7svv70gh1ovv10g10ovv3svv7svv70000gvv1g1g1gvv1g1g1gvv1g3g10000","局":"00000000ovv1ovv1o1g1ovv1ovv1o100o100ovv7ovv7o007ouf7ouf7s6e7suf3cuf3c6o300o10000"};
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
window.cityRoute=function cityRoute(card){
 const {key,city,start,dest}=card;
 const metro=true,high=false,wire=card.panto;
 const hk=city==='香港';
 const snow=['heb1','cc1','sy1','wl1','hh1'].includes(key);
 const spring=['wh2','cd1','cd18','cq1','nj1','su1','hz1','km1','cz1','wx1','gz1'].includes(key);
 const fall=['bj1','bj14','bj19','xa2','jn1','nj1','ly1','sjz1','zz1'].includes(key);
 const palm=['厦门','深圳','广州','南宁','佛山','东莞','香港'].includes(city);
 const water=['上海','重庆','武汉','香港','厦门','福州','南昌','大连','温州','宁波','广州','杭州','长沙','深圳','青岛','天津'].includes(city);
 const tunnel=!('bj1 bj14 sh2 sh11 gz3 gz5 sz11 hkq cd18 cq1 cq10 hz19 wh2 nj1 tj1 qd3 hh1 nb1 wzs1 wx1 xz1 nt1 jh1 jn1 fz1 xm1 nc1 fs2 km1 cc1 lz1'.split(' ').includes(key));
 card.tunnel=tunnel;
 const ground=tunnel?-.62:city==='重庆'?-14.4:-8.85;
 const accent=parseInt(card.color,16)||0x3f8185;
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
  }else if(palm){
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
 function pagoda(x,z){
  for(let j=0;j<5;j++){
   const w=6.39-j*.699;
   box(x,ground+j*3.12+1.6,z,w-.76,3.2,w-.76,0xab4b3c);
   for(const s of [-1,1])box(x+s*w*.295,ground+j*3.12+1.75,z-w*.5,.363,2,.36,0x553937);
   for(let k=0;k<3;k++)box(x,ground+j*3.12+2.5+k*.35,z,w+2.25-k*1.38,.39,w+2.25-k*1.38,0x3c5261);
  }
  box(x,ground+16.91,z,.262,2.867,.262,warning);
 }
 const leaves=spring?[0xea9baf,0xf4aebc,0xf7ccd2,0xc77596,0xb9cf69]:fall?[0xe1a53e,0xd25c30,0xba502f,0xdda349,0xa5ac48]:null;
 const formation=card.formation.reduce((a,v)=>a+v.length,0);
 // Only the leading end of a 16/17-car train fits in this short exercise.
 const arrival=420-Math.min(156,Math.max(78,formation+4));
 const stopEnd=426.6, startEnd=6.6;
 function legend(name,x,y,z,h,c,e=1,side=0){
  const chars=Array.from(name);
  for(let i=0;i<chars.length;i++){
   const a=((chars.length-1)/2-i)*h;
   glyph(chars[i],x+(side?0:a),y,z+a*side,h,c,e,side);
  }
 }
 // Rail heads, webs and feet, rail fastenings, and a stiffened inspection trough.
 function rails(x){
  const track=metro?0x666e7a:high?0x9a9d9b:0x80796e;
  box(x,-.091,272,3.28,.162,568,track);
  for(let i=-17;i<850;i++){
   const z=i*.65;
   top(x,.017,z,2.56,.251,metro?0x949eac:high?0xbbbbb5:0x9c9084);
   plate(x,.008,z-.126,2.55,.018,0x505562);
   if(!x){
    for(const s of [-1,1])top(.754*s,.023,z,.381,.176,0x343d45);
   }
  }
  for(const s of [-1,1]){
   const X=x+s*.754;
   box(X,.040,272,.144,.036,568,0x655b56);
   box(X,.108,272,.03,.111,568,0x7c6556);
   box(X,.158,272,.073,.044,568,0xb8bdc5);
   top(X,.181,272,.048,568,0xf8f5e9,.34);
  }
  if(metro&&!wire){
   box(x+1.251,.289,272,.192,.121,568,0x593c38);
   box(x+1.243,.38,272,.265,.084,568,0xf6ce72);
   for(let z=-7;z<530;z+=5.2)box(x+1.279,.13,z,.273,.257,.242,steel);
  }
  if(metro&&key==='gz5')box(x,.078,272,.465,.076,568,steel);
  if(x)return;
  for(let z=17;z<510;z+=53){
   box(0,.065,z,.67,.093,.472,deep);
   box(0,.12,z,.456,.031,.35,warning);
   box(0,.141,z,.292,.023,.198,0xf4e898);
  }
 }
 rails(0);
 if(!tunnel)rails(5.22);
 function wireRun(){
  const y=5.393;
  if(!wire)return;
  if(tunnel){
   box(0,5.478,272,.14,.16,568,steel);
   for(let z=-7;z<543;z+=11){
    const h=z<startEnd||(z>arrival&&z<stopEnd)?6.205:6.044;
    box(0,(5.55+h)*.5,z,.105,h-5.55,.104,dark);
    box(0,5.583,z,.472,.083,.147,0xa7704f);
   }
   return;
  }
  const gap=metro?28:38;
  for(const x of [0,5.22])box(x,y,272,.026,.026,568,0x4c4140);
  for(let z=-7;z<543;z+=gap){
   for(const s of [-1,1]){
    const x=2.61+s*5.354;
    box(x,3.42,z,.214,7.181,.236,steel);
    box(x,.236,z,.516,.825,.571,concrete);
    for(let j=0;j<4;j++)box(x,1.14+j*.256,z,.238,.126,.254,j%2?warning:deep);
    beam([x,5.41,z],[x-s*1.912,6.717,z],.118,steel);
    const a=2.61+s*2.61;
    const zig=Math.round((z+7)/gap)%2?.19:-.19;
    beam([a+zig,6.73,z],[a,5.412,z],.042,dark);
    for(let j=0;j<3;j++)box(a+zig*.78,6.317+j*.09,z,.224,.055,.141,0x915538);
    for(let i=0;i<4;i++){
     const cy=j=>6.439-.385*(1-square((j-2)*.5));
     beam([a,cy(i),z+gap*i/4],[a,cy(i+1),z+gap*(i+1)/4],.027,0x5b4e44);
     if(i)box(a,(cy(i)+y)*.5,z+gap*i/4,.023,cy(i)-y,.021,dark);
    }
   }
   box(2.61,6.734,z,10.85,.17,.257,steel);
   box(2.61,6.99,z,10.85,.065,.115,dark);
  }
 }
 wireRun();
 function signal(x,z,go){
  box(x,1.114,z,.142,2.41,.153,steel);
  box(x,.262,z,.324,.522,.402,dark);
  box(x,2.602,z,.493,1.272,.292,deep);
  for(let i=-1;i<2;i++){
   const active=go?i===-1:i===1;
   const c=active?(go?0x64ffc4:0xff413b):0x556776;
   plate(x,2.603+i*.374,z-.171,.26,.264,c,active?1:0);
   if(active)plate(x,2.603+i*.374,z-.174,.164,.168,go?0xddffe3:0xffa181,1);
   box(x,2.755+i*.374,z-.26,.341,.045,.264,dark);
  }
 }
 signal(-2.155,9.7,true);
 signal(-2.171,132.8,true);
 signal(-2.171,254.5,true);
 signal(-2.155,435.7,false);
 for(const m of [300,200,100,50,20,10,0]){
  const z=420-m,x=2.108,y=m?2.435:2.681;
  const w=m===0?.848:m>=100?.985:.799;
  const color=m===0?0xb72f1f:m<=50?0xdb881f:0x255779;
  box(x,(y-.31)/2,z,.092,y-.31,.092,steel);
  box(x,y,z,w,.777,.088,milk);
  plate(x,y,z-.054,w-.071,.708,color,.33);
  if(m)digits(m,x,y,z-.065,.43,0xffffff);
  else glyph('停',x,y,z-.065,.614,0xffffff);
 }
 for(const s of [-1,1])for(const i of [-1,1])beam([s*2.05,1.462+i*.24,420.13],[s*1.744,1.462,420.13],.077,0xffd474,1);
 // Platform top is level with the actual passenger floor. Roof colours and
 // mechanical screens follow the service; this short segment is fictional.
 function station(arrive){
  const from=arrive?arrival:-13,to=arrive?stopEnd:startEnd;
  const name=arrive?dest:start;
  const mid=(from+to)/2,w=to-from,span=metro?4.82:6.4,near=1.65,x=-near-span/2;
  box(x,.372,mid,span,1.184,w,0x8f98a1);
  box(x,.953,mid,span,.094,w-.021,0xd9d8d1,.144);
  box(-1.809,1.003,mid,.231,.011,w-.065,warning,.2);
  top(-2.129,1.011,mid,.082,w-.15,accent,.32);
  box(-1.677,.722,mid,.086,.255,w,0x45515f);
  for(let z=from+.69;z<to;z+=.891){
   top(-1.812,1.015,z,.167,.085,0xcd801b);
   if((z-from)%2.67<.892)top(x-.128,1.005,z,span-.896,.039,0xaaaeb5);
  }
  const h=metro?5.061:high?5.935:4.782;
  if(!tunnel){
   box(x,h,mid,span-.195,.296,w,high?milk:concrete);
   box(x-(span-.315)*.5,1.51,mid,.163,1.029,w,steel);
   box(x-(span-.315)*.5,2.103,mid,.087,.11,w,ice);
  }else{
   box(x,h,mid,span-.195,.224,w,0xc8d5dd);
   box(-6.479,3.21,mid,.164,4.42,w,0xb9c4c8,.221);
   box(-6.364,2.927,mid,.064,.387,w,accent,.45);
   for(let z=from+3;z<to-1;z+=3.1)box(-6.37,2.98,z,.141,3.933,.124,steel);
  }
  box(-1.823,h-.097,mid,.171,.339,w,accent,.42);
  for(const a of [x+.984,x-.743])box(a,h-.168,mid,.154,.075,w,0xfff4d7,.921);
  const gap=metro?9.8:12;
  for(let z=from+2.71;z<to-1.9;z+=gap){
   const a=x-.835;
   box(a,h*.5+.421,z,.418,h-.843,.527,tunnel?0xd6d8d8:steel,.12);
   box(a,2.6,z,.438,.512,.546,accent,.29);
   box(a,1.218,z,.614,.456,.682,dark);
   for(const s of [-1,1])beam([a,h-1.152,z],[a+s*1.748,h-.201,z],.177,0x9caebd);
   box(a+.516,1.456,z+1.597,.588,.146,2.457,metro?steel:0xab724c);
   box(a+.368,1.221,z+1.59,.135,.436,2.311,dark);
   if(!tunnel)box(a,ground*.5-.041,z,.822,-ground-.045,.873,concrete);
  }
  if(metro){
   // Screen-door rail, vertical mullions and alternating glass bands. The train
   // side stays visible through open intervals, without a full-opacity pane.
   box(-1.644,3.625,mid-3.78,.092,.318,w-7.56,0x4b6073);
   box(-1.641,3.523,mid-3.78,.111,.055,w-7.56,accent,.84);
   const step=(card.formation[0].length-.7)/(card.headDoors||4);
   for(let j=0;to-9.385-j*step>from+.37;j++){
    const z=to-9.385-j*step;
    for(const s of [-1,1])box(-1.644,2.246,z+s*.83,.105,2.467,.095,0x94a5b5);
    box(-1.655,1.323,z,.067,.623,1.627,0x7a8f9f);
    box(-1.655,2.161,z,.044,.075,1.626,warning,.42);
    box(-1.647,3.382,z,.059,.082,1.623,0xf0f9ea,.83);
   }
  }
  const letter=Math.min(.599,3.562/name.length);
  const y=metro?3.347:3.522;
  const board=(z)=>{
   const x=-3.682, span=4.682;
   box(x,y,z,span-.694,.989,.169,deep);
   plate(x,y-.388,z-.088,span-.713,.167,accent,.76);
   for(const a of [-1,1])box(x+a*(span/2-.674),(h+y+.472)/2,z,.061,h-y-.479,.057,dark);
   legend(name,x,y+.054,z-.103,letter,0xfff3cc,.95);
  };
  board(to-.535);if(arrive)board(from+.354);
 }
 station(false);station(true);

 if(tunnel){
  // Single-track shield bore with liner rings, traction cables, refuges and
  // emergency path. The centre of the track stays unobstructed in both drifts.
  const radii=[[2.565,-.44],[2.924,.42],[3.181,1.426],[3.236,2.503],[3.074,3.373],
   [2.752,4.201],[2.27,4.906],[1.674,5.473],[.918,5.877],[0,6.137]];
  const walls=hk?[0x333743,0x414354]:snow?[0x475361,0x4c5967]:[0x3b4a57,0x425362];
  const warm=['bj2','xa2','gz1','sh1','tj1','cd1','zz1','wh6'].includes(key);
  const white=warm?0xffe5ab:0xc9eeff;
  box(0,-.219,274,14,.104,576,0x333c48);
  function drift(from,to){
   const w=to-from,mid=(to+from)/2;
   for(const s of [-1,1]){
    for(let j=1;j<radii.length;j++){
     const [x,y]=radii[j-1],[X,Y]=radii[j];
     function strip(a,b,k,c){
      const p=[s*x*k,y*k+(1-k)*2.57,a],q=[s*X*k,Y*k+(1-k)*2.57,a];
      const r=[q[0],q[1],b],t=[p[0],p[1],b];
      const n=unit([-s*(Y-y),X-x,0]);
      if(s<0)quad(p,q,r,t,n,c);
      else quad(t,r,q,p,n,c);
     }
     strip(from,to,1,walls[(j+(key.length%2))%2]);
     for(let z=from+.92;z<to-.14;z+=4.71)strip(z,z+.091,.993,j<3?0x242d39:0x29313d);
    }
    for(const y of [.725,.871,1.003,2.61,2.743])box(s*2.88,y,mid,.147,.067,w,0x1d2732);
    box(s*2.804,1.328,mid,.123,.075,w,0x946039);
    box(s*2.655,.212,mid,.576,.714,w,0x535e68);
    top(s*2.388,.574,mid,.069,w,0xc9b170,.25);
    for(let z=from+3.51;z<to-.47;z+=6.84){
     box(s*2.842,1.691,z,.093,2.157,.114,steel);
     box(s*2.615,3.485,z,.157,.25,2.456,0x1b2632);
     box(s*2.549,3.435,z,.116,.127,2.31,white,1);
     if((z-from)%13.68<6.803){
      box(s*2.824,2.022,z+1.84,.305,.698,.572,0x453337);
      box(s*2.7,2.026,z+1.84,.096,.484,.451,0xbd4637,.53);
     }
     if(s===-1){
      box(-2.418,.924,z,.165,.221,.515,0x1ca772,.72);
      box(-2.418,.921,z-.114,.176,.043,.31,0xe7fff2,1);
     }
    }
   }
   // Bright portal rim assembled from the same arched profile.
   for(const s of [-1,1])for(let i=1;i<radii.length;i++){
    const [x,y]=radii[i-1],[X,Y]=radii[i];
    beam([s*x,y,from+.106],[s*X,Y,from+.106],.224,steel);
   }
  }
  drift(startEnd,arrival);drift(stopEnd,567);
  for(const [from,to] of [[-13,startEnd],[arrival,stopEnd]]){
   const span=to-from,mid=(from+to)/2;
   box(-1.603,6.425,mid,10.522,.42,span,0x475768);
   box(3.538,3.083,mid,.278,6.52,span,0x92a3b2,.16);
   box(3.361,2.838,mid,.118,.492,span,accent,.42);
   box(3.331,2.503,mid,.096,.078,span,ice,.37);
   box(3.355,.426,mid,.151,.861,span,0x546671);
   for(let z=from+.74;z<to-.31;z+=7.22){
    box(.197,6.098,z,6.376,.201,.343,0x596375);
    box(3.24,3.12,z,.27,6.31,.36,0x748393);
    box(2.393,5.59,z,.235,.124,3.442,white,1);
    if(z<to-4) {
     box(3.293,2.885,z+2.815,.124,1.901,4.12,deep);
     box(3.197,2.909,z+2.815,.069,1.69,3.91,hk?0xd04752:warm?0xffb877:0x36a7ae,.56);
     // Abstract route diagram with transfer nodes, no external ads.
     box(3.147,2.925,z+2.815,.054,.048,3.245,milk,.77);
     for(let i=0;i<6;i++)box(3.121,2.925,z+1.242+.637*i,.048,i===4?.351:.166,.143,milk,1);
    }
   }
   for(const z of [to-.15,from+.15]){
    box(-4.892,3.209,z,3.56,6.57,.27,0x3d4759);
    box(0,6.188,z,7.337,.577,.22,steel);
    box(0,6.002,z-.132,4.49,.132,.131,accent,.31);
    for(const s of [-1,1]){
     beam([s*3.289,3.88,z],[s*1.168,6.112,z],.569,0x495564);
     beam([s*3.31,4.346,z],[s*1.71,6.148,z],.733,steel);
    }
   }
  }
 }else{
  top(0,ground,251,632,718,snow?0xdbe6ed:0x8db878);
  if(water){
   top(44,ground+.021,231,68,617,0x5a9cb8);
   for(let i=0;i<159;i++)top(range(11,74),ground+.052,range(7,539),range(.85,4.26),.273,0xb4dfeb);
  }
  box(2.61,-.753,263,11.394,1.162,567,concrete);
  box(2.61,-1.521,263,8.72,.525,567,0x909ba6);
  for(let z=-14;z<559;z+=19.84){
   box(2.61,(ground-1.54)*.5,z,2.276,-ground-1.538,1.36,0xb1b6b9);
   box(2.61,-2.12,z,4.711,.723,1.626,concrete);
  }
  for(const s of [-1,1]){
   const off=2.61+5.538*s;
   const segments=s<0?[[startEnd,arrival],[stopEnd,543]]:[[-11,543]];
   for(const [a,b] of segments){
    const w=b-a,mid=(a+b)*.5;
    box(off,.361,mid,.214,1.09,w,0xb3b7b7);
    box(off,.931,mid,.187,.105,w,milk);
    box(off,1.321,mid,.078,.092,w,steel);
    for(let z=a+.224;z<b;z+=5.4)box(off,1.129,z,.083,.452,.103,steel);
   }
   if(!water||s<0){
    const road=2.61+s*12.83;
    top(road,ground+.037,227,6.76,675,0x6d7277);
    top(road+3.243*s,ground+.05,221,.088,641,milk);
    for(let i=0;i<39;i++)top(road,ground+.052,i*12,.113,7.11,milk);
    for(let i=0;i<11;i++)car(road+s*1.75,i*41+range(3,17));
    for(let j=0;j<8;j++)lamp(road-s*3.4,13+j*48);
    for(let i=0;i<23;i++)tree(road+s*4.492,i*22+range(0,4),range(9.47,14.66),leaves);
   }
   const bank=s>0&&water?87:30;
   for(let i=0;i<24;i++){
    skyline(2.61+s*(bank+range(-1.1,2.7)),i*22.81+range(-1,1),range(8,14),range(17,hk?47:37),range(11,18),i%3!==1,hk&&i%3===2);
    if(i%2)skyline(2.61+s*(bank+22+range(.5,8)),i*21.532,range(12,19),range(26,63),range(15,23),false,false);
   }
  }
  if(city==='上海')pearl(26,146);
  if(city==='广州')tower(28,156);
  if(['杭州','南京','武汉','济南','兰州'].includes(city))pagoda(water?17:-12,119);
  if(water){
   const shade=city==='重庆'?0xcb4531:0xdfe7ed;
   for(const s of [-1,1]){
    const x=2.61+s*6.223;
    const arc=t=>[x,1+16*(1-square((t-9)/9)),118+t*5.65];
    for(let i=0;i<18;i++){
     const [,y,z]=arc(i);
     beam(arc(i),arc(i+1),.739,shade);
     box(x,y*.5,z,.097,y,.091,dark);
     if(i>=3&&i<=15&&s>0&&i%3===0)box(2.61,y-.257,z,12.48,.512,.436,shade);
    }
   }
  }
 }

 return data.slice(0,ptr);
};
})();
