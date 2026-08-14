// chrome.runtime.onInstalled.addListener((details) => {
//   const currentVersion = chrome.runtime.getManifest().version
//   const previousVersion = details.previousVersion
//   const reason = details.reason
//   console.log(`Previous Version: ${previousVersion}`)
//   console.log(`Current Version: ${currentVersion}`)
//   switch (reason) {
//     case 'install':
//       console.log('New User installed the extension.')
//       break
//     case 'update':
//       console.log('User has updated their extension.')
//       //   if (currentVersion !== previousVersion) {
//       //     chrome.tabs.create({ url: 'https://baconrad.dev/' })
//       //   }
//       break
//     case 'chrome_update':
//     case 'shared_module_update':
//     default:
//       console.log('Other install events within the browser')
//       break
//   }
// })
let localdateselect_str
let skip_str
let fetchobj={cache: "no-cache"}
chrome.storage.onChanged.addListener((changes) => {
    for (let key in changes) {
        let value = changes[key].newValue
        if (key === 'language') {changeLanguage(value)}
        if (key=='backupstr' && value){
            chrome.storage.local.get('backupconnect',({backupconnect})=>{
                chrome.storage.local.set({backupconnect:(backupconnect?backupconnect + '\n' : "") + value})
            })
        }
    }
})
// let changelocaldateselect = async (select) => {
//     chrome.storage.local.set({localdateselect:select})
// }    
let changeLanguage = async (language) => {
    if (language === 'zh_cn') {
        let data=await fetchData['us']()
        if(!data){
            window.alert('加载国际服数据失败,请检查是否能正常打开国际服市集!!!')
            chrome.storage.local.set({language: 'us',status: 'done',updated: +new Date(),backupstr:'加载 国际服 数据失败!!!'})
            return
        }
        let { items, stats, static,itemname, filters }=await data
        const passivesNotableFile = chrome.runtime.getURL('json/passivesNotable.json')
        let passivesNotable = await fetch(passivesNotableFile).then((res) => res.json())
        let ii=1
        items.result.forEach((category) => {
            let labelarr=passivesNotable[category.id]
            // window.alert(labelarr+'(' + category.label + ')')
            if (!!labelarr){category.label=labelarr + '(' + category.label + ')'}
            // console.log(category.entries)
            category.entries.forEach((item) => {
                if (!!itemname[item.text]){
                    item.text = itemname[item.text] + '(' + item.text + ')'
                }else{
                    // if(typeof item.text === 'undefined'){
                    //     console.log('★★★' +item.type)
                    //     item.text = itemname[item.type] + '(' + item.type + ')'
                    // }else{
                    //     console.log('★★★' +item.type)
                    //     item.text='★★★' + item.text
                    // }
                    
                    if(typeof item.text === 'undefined'){
                        //console.log(ii)
                        if(typeof itemname[item.type] === 'undefined'){
                            console.log('★★★' +item.type)
                            item.text ='★★★' + item.type
                            ii++

                        }else{
                            item.text = itemname[item.type] + '(' + item.type + ')'
                        }
                    }else{
                        //console.log(ii)
                        console.log('★★★' +item.text)
                        ii++
                        item.text='★★★' + item.text
                    }
                }
            })
        })
        // const passivesNotableFile = chrome.runtime.getURL('json/passivesNotable.json')
        // let passivesNotable = await fetch(passivesNotableFile).then((res) => res.json())
        chrome.storage.local.get(['localdateselect','skip'],async ({localdateselect,skip}) => {
            localdateselect_str=localdateselect
            skip_str=skip
            data=await fetchData[language]()
            if(!data){
                window.alert('加载国服数据失败!!!'+localdateselect)
                chrome.storage.local.set({language: 'us',status: 'done',updated: +new Date(),backupstr:'加载 国服 数据失败!!!'})
                return
            }
            let { stats: zh_stats, static: zh_static,filters:zh_filters}=data
            let passivesNotablenumstr='\n'
            if (!!zh_stats?.result[0]?.entries) {
                let translate_stat = {}
                let affix = {}
                zh_stats.result.forEach((category) => {
                    category.entries.forEach((item) => {
                        translate_stat[item.id] = item.text
                        if (!!item.option){
                            item.option.options.forEach((optionobj) => {
                                translate_stat[item.id + "option" + optionobj.id] = optionobj.text
                            })
                        }
                    })
                    translate_stat['label' + category.entries[0].type]=passivesNotable[category.entries[0].type] || category.label
                })
                affix.delvestr={}
                affix.roomxz={}
                stats.result.forEach((category) => {
                category.entries.forEach((item) => {
                        affix[item.id]={u: item.text}
                        let haveTranslate = passivesNotable[item.id]?.n || passivesNotable[item.id] || translate_stat[item.id] || null
                        let str=''
                        if (!!~item.id.search('stat_2954116742|stat_3459808765|stat_1898784841|stat_1422267548')&& haveTranslate){
                            str='涂油:'
                            haveTranslate=haveTranslate.replace('(秒)', '（第二）').replace(/ /g, '')
                        }else if(!!~item.id.search('stat_1190333629|stat_2460506030')){str='升华珠宝:'}
                        else if(!!~item.id.search('stat_3948993189|stat_3086156145')){str='星团珠宝:'}
                        else if(!!~item.id.search('indexable_skill') && haveTranslate){
                            str="龙牙之翔(仿品):"
                            haveTranslate=haveTranslate.replace(/所有 # 宝石等级 \+(.+)/,'所有 $1 宝石等级 +#')
                        }
                        affix[item.id].z = haveTranslate
                        if (!!item.option){
                            affix[item.id].o={}
                            item.option.options.forEach((optionobj) => {
                                let fixstr=passivesNotable[optionobj.text]?.n || passivesNotable[optionobj.text]
                                let res=translate_stat[item.id + "option" + optionobj.id]
                                if (!!fixstr || !!res){
                                    affix[item.id].o[optionobj.text]= fixstr ||  res
                                    optionobj.text = (fixstr || res) + '(' + optionobj.text +')'
                                }
                            })
                        }
                        if (!!~item.id.search('pseudo_temple')){//内有房间修正
                            let usname=item.text.replace("Has Room: ","")
                            let zhname=translate_stat[item.id].replace(/内?有房间：/,'')
                            affix.roomxz[usname]=zhname
                        }
                        if (category.label=='Delve'){//化石fix
                            if(!!affix[item.id]?.z){affix.delvestr[item.text]=affix[item.id].z}
                        }   
                        if(haveTranslate) { item.text = str + haveTranslate + '(' + item.text + ')' }                            
                    })
                    category.label=translate_stat['label' + category.entries[0].type] || category.label
                })
                chrome.storage.local.set({ cache_us: {itemname,affix,passivesNotable}})
                stats.resultstr=zh_stats.resultstr
                stats.datatype=zh_stats.datatype
            }
            if (!!zh_static?.result[0]?.entries){
                let translate_static = {}
                zh_static.result.forEach((category) => {
                    category.entries.forEach((item) => {
                    	translate_static[item.id] = item.text
                    })
                    translate_static[category.id] = category.label
                })
                static.result.forEach((category) => {
                    category.entries.forEach((item) => {
                    	let haveTranslate
                    	if(item.id!='sep'){
                    		haveTranslate = translate_static[item.id]
                    	}
                        //let haveTranslate = translate_static[item.id]
                        if (!!haveTranslate) {
                        	//console.log(haveTranslate)
                        	item.text = haveTranslate
                        }
                    })
                    category.label=passivesNotable[category.label] || translate_static[category.id] || category.label
                })   
            }
            filters = zh_filters
            //console.log(filters)
            // finish
            chrome.storage.local.set({
              translation: { items, stats, static,filters},
              status: 'done',
              updated: +new Date(),
              statusUI: 'progress',
            })
            chrome.storage.local.get('translation', ({translation}) => {
                //console.log(translation)
                //console.log(translation.stats)
                //console.log(translation.stats.localdateselect)
                // if (!!translation.stats.localdateselect){
                //     chrome.storage.local.set({ uiLanguage: 'Zh',select:true})
                //     window.alert(translation.stats.localdateselect)
                // }else{
                //     window.alert('保存国服数据失败!!!')
                //     chrome.storage.local.set({language: 'us',statusUI: 'done',updated: +new Date()})
                // }
                if(!!translation.stats.resultstr){
                    chrome.storage.local.set({updated: +new Date(),backupstr:translation.stats.resultstr,datatype:translation.stats.datatype})
                }else{
                    chrome.storage.local.set({language:'us',updated:+new Date(),backupstr:'保存国服数据失败!!!'})
                }
            })
        })
    }
}
// let changeUILanguage = async (UILanguage) => {
//     let UILanguageJSON = {}
//     chrome.storage.local.get('language', ({ language }) => {
//         if (language === 'zh_cn') {
//             (async ()=>{
//                 let translateFile = chrome.runtime.getURL('json/interface.json')
//                 let translateText = await fetch(translateFile).then((res) => res.json())
//                 setUILanguage(UILanguage, translateText)
//             })()
//         }
//         if (language === 'us') { setUILanguage(UILanguage, UILanguageJSON)}
//     })
// }
// let setUILanguage = (UILanguage, UILanguageJSON) => {
//     if (UILanguage === 'ZhUs') {
//         Object.keys(UILanguageJSON).forEach((objectKey) => {
//             UILanguageJSON[objectKey] = UILanguageJSON[objectKey] + ' (' + objectKey + ') '
//         })
//     }
//     if(UILanguage != 'Us'){
//         UILanguageJSON.UILanguagestr=true
//         chrome.storage.local.set({
//             UILanguage: UILanguageJSON,
//         })
//         chrome.storage.local.get('UILanguage', ({ UILanguage }) => {
//             if(!UILanguage.UILanguagestr){
//                 window.alert('保存界面数据失败!!!')
//             }
//             chrome.storage.local.set({statusUI: 'done',updated: +new Date()})
//         })
//     }else{
//         chrome.storage.local.set({
//             UILanguage: {},
//             statusUI: 'done',
//             updated: +new Date(),
//         })  
//     }
// }
let fetchData = {
	async us() {
        let us_url = 'https://www.pathofexile.com/api/trade/data/'
		let items = await fetch(`${us_url}items`,fetchobj).then((res) => res.json())
		let stats = await fetch(`${us_url}stats`,fetchobj).then((res) => res.json())
		let static = await fetch(`${us_url}static`,fetchobj).then((res) => res.json())
        let filters = await fetch(`${us_url}filters`,fetchobj).then((res) => res.json())
        const translateFile = chrome.runtime.getURL('json/item.json')
        let itemname = await fetch(translateFile).then((res) => res.json()) 
		return { items, stats, static,itemname,filters }
	},   //'https://web.poe.garena.tw/api/trade/data/'
	// async zh_cn() {
    //     let zh_url
    //     let stats
    //     let static
    //     let items
    //     let str=''
    //     //localdateselect_str='cache'
    //     console.log(localdateselect_str)
    //     if(localdateselect_str != 'cache'){
    //         zh_url = 'https://poe.game.qq.com/api/trade/data/'
    //         stats = await fetch(`${zh_url}stats`).then((res) => res.text())
    //         if(!!~stats.indexOf('"result":')){
    //             stats=JSON.parse(stats)
    //             console.log(stats)
    //             static = await fetch(`${zh_url}static`).then((res) => res.json())
    //             items = await fetch(`${zh_url}items`).then((res) => res.json())
    //             stats.localdateselect='保存国服数据成功 => (原始)'
    //         }else{
    //             localdateselect_str='cache'
    //             chrome.storage.local.set({ localdateselect: localdateselect_str })
    //             str='检测到原始数据不可用!!!!\n(当前浏览器没登录国服市集,或者国服市集处于维护状态),\n切换到备用数据\n\n'
    //         }
    //     }
    //     if (localdateselect_str==='cache'){
    //         zh_url = 'https://gitee.com/a643226422/poe/raw/master/'
    //         stats = await fetch(`${zh_url}stats`).then((res) => res.json())
    //         static = await fetch(`${zh_url}static`).then((res) => res.json())
    //         items = await fetch(`${zh_url}items`).then((res) => res.json())
    //         if (!!skip_str)(str='数据选择受【程序员】在线fix !!!!\n\n')
    //         stats.localdateselect=str + '保存 国服 数据成功 => (备用),同步日期:' + stats.update
    //     }
    //     if (!!stats?.result && !!static?.result){
    //         return { stats, static,items }
    //     }else{
    //         return null
    //     }
	// },
    async zh_cn() {
        let zh_url,stats,static,filters,back_url
        back_url = 'https://gitee.com/a643226422/poe1/raw/master/'
        zh_url = 'https://poe.game.qq.com/api/trade/data/'
        // tw_url = 'https://pathofexile.tw/api/trade2/data/'
        if(!skip_str){
            //zh_url = 'https://poe.game.qq.com/api/trade/data/'
            
            stats = await fetch(`${zh_url}stats`,fetchobj).then((res) => res.text())
            if(!!~stats.indexOf('"result":')){stats=JSON.parse(stats)}
            static = await fetch(`${zh_url}static`,fetchobj).then((res) => res.text())
            if(!!~static.indexOf('"result":')){static=JSON.parse(static)}
            //filters ='{"result":[{"id":"type_filters","title":"类型过滤器","filters":[{"id":"category","text":"物品类型","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"weapon","text":"任何武器"},{"id":"weapon.one","text":"单手武器"},{"id":"weapon.onemelee","text":"单手近战武器"},{"id":"weapon.twomelee","text":"双手近战武器"},{"id":"weapon.bow","text":"弓"},{"id":"weapon.claw","text":"爪"},{"id":"weapon.dagger","text":"任何匕首"},{"id":"weapon.basedagger","text":"基础匕首"},{"id":"weapon.runedagger","text":"符文匕首"},{"id":"weapon.oneaxe","text":"单手斧"},{"id":"weapon.onesword","text":"任意单手剑"},{"id":"weapon.basesword","text":"基础单手剑"},{"id":"weapon.rapier","text":"细剑"},{"id":"weapon.onemace","text":"任意单手锤"},{"id":"weapon.basemace","text":"基础单手锤"},{"id":"weapon.sceptre","text":"短杖"},{"id":"weapon.staff","text":"任何长杖"},{"id":"weapon.basestaff","text":"基础长杖"},{"id":"weapon.warstaff","text":"战争长杖"},{"id":"weapon.twoaxe","text":"双手斧"},{"id":"weapon.twomace","text":"双手锤"},{"id":"weapon.twosword","text":"双手剑"},{"id":"weapon.wand","text":"法杖"},{"id":"weapon.rod","text":"鱼竿"},{"id":"armour","text":"任何护甲"},{"id":"armour.chest","text":"胸甲"},{"id":"armour.boots","text":"鞋子"},{"id":"armour.gloves","text":"手套"},{"id":"armour.helmet","text":"头部"},{"id":"armour.shield","text":"盾"},{"id":"armour.quiver","text":"箭袋"},{"id":"accessory","text":"任何配件"},{"id":"accessory.amulet","text":"项链"},{"id":"accessory.belt","text":"腰带"},{"id":"accessory.ring","text":"戒指"},{"id":"accessory.trinket","text":"饰品"},{"id":"gem","text":"任何宝石"},{"id":"gem.activegem","text":"技能宝石"},{"id":"gem.supportgem","text":"辅助宝石"},{"id":"gem.supportgemplus","text":"强化辅助宝石"},{"id":"jewel","text":"任何珠宝"},{"id":"jewel.base","text":"基础珠宝"},{"id":"jewel.abyss","text":"深渊珠宝"},{"id":"jewel.cluster","text":"星团珠宝"},{"id":"flask","text":"药剂"},{"id":"map","text":"地图"},{"id":"map.fragment","text":"地图碎片"},{"id":"map.breachstone","text":"裂隙石"},{"id":"map.invitation","text":"贤主之邀"},{"id":"map.scarab","text":"圣甲虫"},{"id":"leaguestone","text":"赛季石"},{"id":"memoryline","text":"回忆线"},{"id":"card","text":"命运卡"},{"id":"monster.beast","text":"已捕魔物"},{"id":"heistequipment","text":"任何赏金物品"},{"id":"heistequipment.heistweapon","text":"赏金猎人装备"},{"id":"heistequipment.heisttool","text":"赏金猎人工具"},{"id":"heistequipment.heistutility","text":"赏金猎人披风"},{"id":"heistequipment.heistreward","text":"赏金猎人胸针"},{"id":"heistmission","text":"赏金任务"},{"id":"heistmission.contract","text":"赏金契约"},{"id":"heistmission.blueprint","text":"赏金蓝图"},{"id":"logbook","text":"任意先祖秘藏日志"},{"id":"sanctum.research","text":"永生禁域研究"},{"id":"sanctum.relic","text":"禁域遗物"},{"id":"tincture","text":"任意酊剂"},{"id":"corpse","text":"任意灵柩"},{"id":"idol","text":"Any Idol"},{"id":"currency","text":"任何通货"},{"id":"currency.piece","text":"任何碎片"},{"id":"currency.resonator","text":"共振器"},{"id":"currency.fossil","text":"化石"},{"id":"currency.incubator","text":"孕育石"},{"id":"currency.heistobjective","text":"赏金目标"},{"id":"currency.omen","text":"预兆"},{"id":"currency.tattoo","text":"文身"}]}},{"id":"rarity","text":"物品稀有度","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"normal","text":"一般"},{"id":"magic","text":"魔法的"},{"id":"rare","text":"稀有的"},{"id":"unique","text":"传奇的"},{"id":"uniquefoil","text":"传奇（烫金）"},{"id":"nonunique","text":"任何非传奇"}]}}]},{"id":"weapon_filters","title":"武器过滤","hidden":true,"filters":[{"id":"damage","text":"伤害","minMax":true},{"id":"aps","text":"每秒攻击次数","minMax":true},{"id":"crit","text":"暴击几率","minMax":true},{"id":"dps","text":"每秒伤害","minMax":true},{"id":"pdps","text":"每秒物理伤害","minMax":true},{"id":"edps","text":"每秒元素伤害","minMax":true}]},{"id":"armour_filters","title":"护甲过滤","hidden":true,"filters":[{"id":"ar","text":"护甲","tip":"包括基础数值、本地词缀、最大品质","minMax":true},{"id":"ev","text":"闪避","tip":"包括基础数值、本地词缀、最大品质","minMax":true},{"id":"es","text":"能量护盾","tip":"包括基础数值、本地词缀、最大品质","minMax":true},{"id":"ward","text":"结界","tip":"包括基础数值、本地词缀、最大品质","minMax":true},{"id":"block","text":"格挡","tip":"包括基础数值和本地词缀","minMax":true},{"id":"base_defence_percentile","text":"基础百分比","tip":"所有基础防御的百分数，平均（0-100%）","minMax":true}]},{"id":"socket_filters","title":"插槽过滤","hidden":true,"filters":[{"id":"sockets","text":"插槽","fullSpan":true,"sockets":true,"minMax":true},{"id":"links","text":"连接","fullSpan":true,"sockets":true,"minMax":true}]},{"id":"req_filters","title":"需求","hidden":true,"filters":[{"id":"lvl","text":"等级","minMax":true},{"id":"str","text":"力量","minMax":true},{"id":"dex","text":"敏捷","minMax":true},{"id":"int","text":"智慧","minMax":true},{"id":"class","text":"角色","option":{"options":[{"id":null,"text":"任何"},{"id":"scion","text":"贵族"},{"id":"marauder","text":"野蛮人"},{"id":"ranger","text":"游侠"},{"id":"witch","text":"女巫"},{"id":"duelist","text":"决斗者"},{"id":"templar","text":"圣堂武僧"},{"id":"shadow","text":"暗影刺客"}]}}]},{"id":"map_filters","title":"地图过滤器","hidden":true,"filters":[{"id":"map_tier","text":"地图等级","minMax":true},{"id":"map_packsize","text":"地图包","minMax":true},{"id":"map_iiq","text":"地图物品掉落数量","minMax":true},{"id":"map_iir","text":"地图物品稀有度","minMax":true},{"id":"area_level","text":"区域等级","minMax":true},{"id":"map_series","text":"地图系列","option":{"options":[{"id":null,"text":"任何"},{"id":"current","text":"当前"},{"id":"settlers","text":"君锋城下"},{"id":"necropolis","text":"死寂亡城"},{"id":"azmeri","text":"迷虫之雾"},{"id":"ancestor","text":"命运试炼"},{"id":"crucible","text":"古神熔炉"},{"id":"sanctum","text":"禁域"},{"id":"lake","text":"卡兰德"},{"id":"sentinel","text":"护卫"},{"id":"archnemesis","text":"罪恶枷锁"},{"id":"scourge","text":"异度天灾"},{"id":"expedition","text":"先祖秘藏"},{"id":"ritual","text":"S14驱灵赛季"},{"id":"heist","text":"S13夺宝赛季"},{"id":"harvest","text":"S12庄园赛季"},{"id":"delirium","text":"惊悸迷雾"},{"id":"metamorph","text":"S10灾变"},{"id":"blight","text":"菌潮"},{"id":"legion","text":"军团"},{"id":"synthesis","text":"虚空忆境"},{"id":"betrayal","text":"背叛者"},{"id":"warfortheatlas","text":"异界争夺战"},{"id":"atlasofworlds","text":"异界图鉴"},{"id":"theawakening","text":"大觉醒"},{"id":"original","text":"遗产"}]}},{"id":"map_blighted","text":"菌潮地图","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"map_uberblighted","text":"菌潮灭绝地图","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"map_completion_reward","text":"地图完成奖励","fullSpan":true,"option":{"knownItem":{"uniques":true}}}]},{"id":"heist_filters","title":"夺宝玩法过滤","hidden":true,"filters":[{"id":"heist_wings","text":"发现的侧厅","minMax":true},{"id":"heist_max_wings","text":"总侧厅","minMax":true},{"id":"heist_escape_routes","text":"发现逃亡路线","minMax":true},{"id":"heist_max_escape_routes","text":"总逃亡路线","minMax":true},{"id":"heist_reward_rooms","text":"破解的奖励室","minMax":true},{"id":"heist_max_reward_rooms","text":"总奖励室","minMax":true},{"id":"heist_objective_value","text":"契约目标价值","halfSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"moderate","text":"价值中等"},{"id":"high","text":"价值很高"},{"id":"precious","text":"珍稀之物"},{"id":"priceless","text":"无价之宝"}]}},{"id":"heist_lockpicking","text":"解密术等级","minMax":true},{"id":"heist_brute_force","text":"凶蛮之力等级","minMax":true},{"id":"heist_perception","text":"洞察等级","minMax":true},{"id":"heist_demolition","text":"爆破等级","minMax":true},{"id":"heist_counter_thaumaturgy","text":"逆向奇术等级","minMax":true},{"id":"heist_trap_disarmament","text":"解除陷阱等级","minMax":true},{"id":"heist_agility","text":"灵敏等级","minMax":true},{"id":"heist_deception","text":"欺诈等级","minMax":true},{"id":"heist_engineering","text":"工程学等级","minMax":true}]},{"id":"sanctum_filters","title":"禁域过滤","hidden":true,"filters":[{"id":"sanctum_resolve","text":"坚毅","minMax":true},{"id":"sanctum_max_resolve","text":"最大坚毅","minMax":true},{"id":"sanctum_inspiration","text":"启迪","minMax":true},{"id":"sanctum_gold","text":"耀金币","minMax":true}]},{"id":"ultimatum_filters","title":"致命贪婪过滤器","hidden":true,"filters":[{"id":"ultimatum_challenge","text":"挑战类型","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"Exterminate","text":"击败的怪物波数"},{"id":"Survival","text":"幸存"},{"id":"Defense","text":"保护祭坛"},{"id":"Conquer","text":"站进石圈"}]}},{"id":"ultimatum_reward","text":"奖励类型","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"DoubleCurrency","text":"通货"},{"id":"DoubleDivCards","text":"命运卡"},{"id":"MirrorRare","text":"镜像稀有物品"},{"id":"ExchangeUnique","text":"传奇物品"}]}},{"id":"ultimatum_input","text":"需要的物品","fullSpan":true,"option":{"knownItem":{"uniques":true,"cards":true,"currency":true}}},{"id":"ultimatum_output","text":"奖励传奇物品","fullSpan":true,"option":{"knownItem":{"uniques":true}}}]},{"id":"misc_filters","title":"其他","hidden":true,"filters":[{"id":"quality","text":"品质","minMax":true},{"id":"ilvl","text":"物品等级","minMax":true},{"id":"gem_level","text":"技能宝石等级","minMax":true},{"id":"gem_level_progress","text":"宝石经验 %","minMax":true},{"id":"gem_transfigured","text":"改造宝石","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"gem_vaal","text":"瓦尔宝石","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"fractured_item","text":"分裂之物","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"synthesised_item","text":"忆境物品","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"searing_item","text":"焚界者物品","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"tangled_item","text":"灭界者物品","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"memory_level","text":"Memory Strands","minMax":true,"halfSpan":true},{"id":"identified","text":"已鉴定","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"corrupted","text":"已污染","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"mirrored","text":"已复制","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"split","text":"分裂","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"crafted","text":"工艺的","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"veiled","text":"影匿","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"foreseeing","text":"预知未来","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"talisman_tier","text":"魔符等级","minMax":true},{"id":"stored_experience","text":"存储的经验","minMax":true},{"id":"stack_size","text":"堆叠数量","minMax":true},{"id":"alternate_art","text":"特效","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"foil_variation","text":"烫金变体","option":{"options":[{"id":null,"text":"任何"},{"id":"none","text":"无"},{"id":"0","text":"彩虹（默认）"},{"id":"voidborn","text":"任意虚空血脉版本"},{"id":"1","text":"紫晶"},{"id":"2","text":"翠绿"},{"id":"3","text":"红玉"},{"id":"4","text":"钴蓝"},{"id":"5","text":"夕阳"},{"id":"6","text":"黄金"},{"id":"celestial","text":"任意众星版本"},{"id":"7","text":"众星石英"},{"id":"8","text":"众星红玉"},{"id":"9","text":"众星翡翠"},{"id":"10","text":"众星黄金"},{"id":"11","text":"众星珠玉"},{"id":"12","text":"众星紫晶"}]}},{"id":"corpse_type","text":"灵柩类型","option":{"options":[{"id":null,"text":"任何"},{"id":"eldritch","text":"古灵"},{"id":"demon","text":"恶魔"},{"id":"construct","text":"构造体"},{"id":"undead","text":"亡灵"},{"id":"beast","text":"野兽"},{"id":"humanoid","text":"人形"}]}},{"id":"scourge_tier","text":"异度天灾位阶","minMax":true},{"id":"crucible_item","text":"熔炉物品","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}}]},{"id":"trade_filters","title":"交易过滤","hidden":true,"filters":[{"id":"account","text":"卖家帐号","fullSpan":true,"input":{"placeholder":"输入账号名"}},{"id":"collapse","text":"按账号收起列表","fullSpan":true,"option":{"options":[{"id":null,"text":"否"},{"id":"true","text":"是"}]}},{"id":"indexed","text":"已上架","fullSpan":true,"option":{"options":[{"id":null,"text":"任何时间"},{"id":"1hour","text":"一小时前"},{"id":"3hours","text":"3小时前"},{"id":"12hours","text":"12小时前"},{"id":"1day","text":"一日前"},{"id":"3days","text":"3日前"},{"id":"1week","text":"一周前"},{"id":"2weeks","text":"两周前"},{"id":"1month","text":"一月前"},{"id":"2months","text":"两月前"}]}},{"id":"sale_type","text":"交易类型","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"strict_auto_buyout","text":"交易精确一口价"},{"id":"auto_buyout","text":"交易一口价"},{"id":"priced","text":"交易报盘或固定价"},{"id":"priced_with_info","text":"备注标价"},{"id":"unpriced","text":"无定价"}]}},{"id":"price","text":"一口价","fullSpan":true,"option":{"options":[{"id":null,"text":"混沌石"},{"id":"chaos_divine","text":"混沌石或神圣石"},{"id":"chaos","text":"混沌石"},{"id":"exalted","text":"崇高石"},{"id":"divine","text":"神圣石"},{"id":"blessed","text":"祝福石"},{"id":"chisel","text":"制图订"},{"id":"chrome","text":"幻色石"},{"id":"gcp","text":"珠宝匠的棱镜"},{"id":"jewellers","text":"工匠石"},{"id":"scour","text":"重铸石"},{"id":"regret","text":"后悔石"},{"id":"fusing","text":"链接石"},{"id":"chance","text":"机会石"},{"id":"alt","text":"改造石"},{"id":"alch","text":"点金石"},{"id":"regal","text":"富豪石"},{"id":"vaal","text":"瓦尔宝珠"}]},"minMax":true}]}]}'
            filters = await fetch(`${zh_url}filters`,fetchobj).then((res) => res.text())
            //filters ='{"result":[{"id":"type_filters","title":"类型过滤器","filters":[{"id":"category","text":"物品类型","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"weapon","text":"武器"},{"id":"weapon.one","text":"單手武器"},{"id":"weapon.onemelee","text":"單手近戰武器"},{"id":"weapon.twomelee","text":"雙手近戰武器"},{"id":"weapon.bow","text":"弓"},{"id":"weapon.claw","text":"爪"},{"id":"weapon.dagger","text":"任一匕首"},{"id":"weapon.basedagger","text":"基礎匕首"},{"id":"weapon.runedagger","text":"符紋匕首"},{"id":"weapon.oneaxe","text":"單手斧"},{"id":"weapon.onesword","text":"任何單手劍"},{"id":"weapon.basesword","text":"基礎單手劍"},{"id":"weapon.rapier","text":"細劍"},{"id":"weapon.onemace","text":"任何單手錘"},{"id":"weapon.basemace","text":"基礎單手錘"},{"id":"weapon.sceptre","text":"權杖"},{"id":"weapon.staff","text":"任一長杖"},{"id":"weapon.basestaff","text":"基礎長杖"},{"id":"weapon.warstaff","text":"征戰長杖"},{"id":"weapon.twoaxe","text":"雙手斧"},{"id":"weapon.twomace","text":"雙手錘"},{"id":"weapon.twosword","text":"雙手劍"},{"id":"weapon.wand","text":"法杖"},{"id":"weapon.rod","text":"釣竿"},{"id":"armour","text":"護甲"},{"id":"armour.chest","text":"胸甲"},{"id":"armour.boots","text":"鞋子"},{"id":"armour.gloves","text":"手套"},{"id":"armour.helmet","text":"頭部"},{"id":"armour.shield","text":"盾"},{"id":"armour.quiver","text":"箭袋"},{"id":"accessory","text":"配件"},{"id":"accessory.amulet","text":"項鍊"},{"id":"accessory.belt","text":"腰帶"},{"id":"accessory.ring","text":"戒指"},{"id":"accessory.trinket","text":"飾品"},{"id":"gem","text":"任何寶石"},{"id":"gem.activegem","text":"技能寶石"},{"id":"gem.supportgem","text":"輔助寶石"},{"id":"gem.supportgemplus","text":"覺醒輔助寶石"},{"id":"jewel","text":"任何珠寶"},{"id":"jewel.base","text":"基礎珠寶"},{"id":"jewel.abyss","text":"深淵珠寶"},{"id":"jewel.cluster","text":"星團珠寶"},{"id":"flask","text":"藥劑"},{"id":"map","text":"地圖"},{"id":"map.fragment","text":"地圖碎片"},{"id":"map.breachstone","text":"裂痕石"},{"id":"map.invitation","text":"釋界之邀"},{"id":"map.scarab","text":"聖甲蟲"},{"id":"leaguestone","text":"聯盟石"},{"id":"memoryline","text":"記憶線"},{"id":"card","text":"命運卡"},{"id":"monster.beast","text":"已捕獲野獸"},{"id":"heistequipment","text":"任何劫盜裝備"},{"id":"heistequipment.heistweapon","text":"劫盜裝備"},{"id":"heistequipment.heisttool","text":"劫盜工具"},{"id":"heistequipment.heistutility","text":"劫盜披風"},{"id":"heistequipment.heistreward","text":"劫盜胸針"},{"id":"heistmission","text":"任何劫盜任務"},{"id":"heistmission.contract","text":"劫盜契約書"},{"id":"heistmission.blueprint","text":"劫盜藍圖"},{"id":"logbook","text":"任何探險日誌"},{"id":"sanctum.research","text":"聖域研究"},{"id":"sanctum.relic","text":"聖域聖物"},{"id":"tincture","text":"任何萃取物"},{"id":"corpse","text":"任何屍體"},{"id":"idol","text":"任何魔偶"},{"id":"currency","text":"任何通貨"},{"id":"currency.piece","text":"傳奇碎片"},{"id":"currency.resonator","text":"鑄新儀"},{"id":"currency.fossil","text":"化石"},{"id":"currency.incubator","text":"培育器"},{"id":"currency.heistobjective","text":"劫盜目標"},{"id":"currency.omen","text":"預兆"},{"id":"currency.tattoo","text":"紋身"}]}},{"id":"rarity","text":"物品稀有度","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"normal","text":"一般"},{"id":"magic","text":"魔法"},{"id":"rare","text":"稀有"},{"id":"unique","text":"傳奇"},{"id":"uniquefoil","text":"傳奇 (貼模)"},{"id":"nonunique","text":"非傳奇道具"}]}}]},{"id":"weapon_filters","title":"武器过滤","hidden":true,"filters":[{"id":"damage","text":"伤害","minMax":true},{"id":"aps","text":"每秒攻擊速度","minMax":true},{"id":"crit","text":"暴擊機率","minMax":true},{"id":"dps","text":"每秒伤害","minMax":true},{"id":"pdps","text":"物理傷害","minMax":true},{"id":"edps","text":"元素傷害","minMax":true}]},{"id":"armour_filters","title":"护甲过滤","hidden":true,"filters":[{"id":"ar","text":"護甲","tip":"包含基礎值、區域詞綴和最大品質","minMax":true},{"id":"ev","text":"閃避值","tip":"包含基礎值、區域詞綴和最大品質","minMax":true},{"id":"es","text":"能量護盾","tip":"包含基礎值、區域詞綴和最大品質","minMax":true},{"id":"ward","text":"保護","tip":"包含基礎值、區域詞綴和最大品質","minMax":true},{"id":"block","text":"格檔","tip":"包含基礎值和區域詞綴","minMax":true},{"id":"base_defence_percentile","text":"基礎百分比","tip":"所有基礎防禦骰出的百分比，平均 (0-100%)","minMax":true}]},{"id":"socket_filters","title":"插槽过滤","hidden":true,"filters":[{"id":"sockets","text":"插槽","fullSpan":true,"sockets":true,"minMax":true},{"id":"links","text":"連結","fullSpan":true,"sockets":true,"minMax":true}]},{"id":"req_filters","title":"需求","hidden":true,"filters":[{"id":"lvl","text":"等級","minMax":true},{"id":"str","text":"力量","minMax":true},{"id":"dex","text":"敏捷","minMax":true},{"id":"int","text":"智慧","minMax":true},{"id":"class","text":"角色","option":{"options":[{"id":null,"text":"任何"},{"id":"scion","text":"貴族"},{"id":"marauder","text":"野蠻人"},{"id":"ranger","text":"遊俠"},{"id":"witch","text":"女巫"},{"id":"duelist","text":"決鬥者"},{"id":"templar","text":"聖騎士"},{"id":"shadow","text":"暗影刺客"}]}}]},{"id":"map_filters","title":"地图过滤器","hidden":true,"filters":[{"id":"map_tier","text":"地圖階級","minMax":true},{"id":"map_packsize","text":"地圖大小","minMax":true},{"id":"map_iiq","text":"地圖物品掉落數量","minMax":true},{"id":"map_iir","text":"地圖物品稀有度","minMax":true},{"id":"area_level","text":"區域等級","minMax":true},{"id":"map_series","text":"地圖系列","option":{"options":[{"id":null,"text":"任何"},{"id":"current","text":"當前"},{"id":"settlers","text":"居民們"},{"id":"necropolis","text":"魔影墓場"},{"id":"azmeri","text":"禁咒"},{"id":"ancestor","text":"祖靈"},{"id":"crucible","text":"熔火冥獄"},{"id":"sanctum","text":"聖域"},{"id":"lake","text":"卡蘭德"},{"id":"sentinel","text":"守望聯盟"},{"id":"archnemesis","text":"宿敵聯盟"},{"id":"scourge","text":"災魘聯盟"},{"id":"expedition","text":"探險聯盟"},{"id":"ritual","text":"邪靈祭祀"},{"id":"heist","text":"劫盜同盟"},{"id":"harvest","text":"豐收忌劫"},{"id":"delirium","text":"譫妄異域"},{"id":"metamorph","text":"鍊魔聯盟"},{"id":"blight","text":"凋落禁地"},{"id":"legion","text":"戰亂之殤"},{"id":"synthesis","text":"尋夢追憶"},{"id":"betrayal","text":"反叛聯盟"},{"id":"warfortheatlas","text":"烽火輿圖"},{"id":"atlasofworlds","text":"異界輿圖"},{"id":"theawakening","text":"大覺醒"},{"id":"original","text":"不朽聯盟"}]}},{"id":"map_blighted","text":"凋落的地圖","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"map_uberblighted","text":"凋落蔓延地圖","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"map_completion_reward","text":"完成地圖獎勵","fullSpan":true,"option":{"knownItem":{"uniques":true}}}]},{"id":"heist_filters","title":"夺宝玩法过滤","hidden":true,"filters":[{"id":"heist_wings","text":"已揭露側廂","minMax":true},{"id":"heist_max_wings","text":"總側廂","minMax":true},{"id":"heist_escape_routes","text":"已揭露逃脫路線","minMax":true},{"id":"heist_max_escape_routes","text":"總逃脫路線","minMax":true},{"id":"heist_reward_rooms","text":"已揭露暗房","minMax":true},{"id":"heist_max_reward_rooms","text":"總暗房","minMax":true},{"id":"heist_objective_value","text":"契約書標的價值","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"moderate","text":"中等價值"},{"id":"high","text":"高等價值"},{"id":"precious","text":"珍寶"},{"id":"priceless","text":"無價"}]}},{"id":"heist_lockpicking","text":"開鎖等級","minMax":true},{"id":"heist_brute_force","text":"蠻力等級","minMax":true},{"id":"heist_perception","text":"洞察力等級","minMax":true},{"id":"heist_demolition","text":"拆除等級","minMax":true},{"id":"heist_counter_thaumaturgy","text":"解咒師等級","minMax":true},{"id":"heist_trap_disarmament","text":"陷阱拆除等級","minMax":true},{"id":"heist_agility","text":"靈巧等級","minMax":true},{"id":"heist_deception","text":"詐欺等級","minMax":true},{"id":"heist_engineering","text":"工程等級","minMax":true}]},{"id":"sanctum_filters","title":"禁域过滤","hidden":true,"filters":[{"id":"sanctum_resolve","text":"決心","minMax":true},{"id":"sanctum_max_resolve","text":"最大決心","minMax":true},{"id":"sanctum_inspiration","text":"啟發","minMax":true},{"id":"sanctum_gold","text":"奧瑞厄斯幣","minMax":true}]},{"id":"ultimatum_filters","title":"致命贪婪过滤器","hidden":true,"filters":[{"id":"ultimatum_challenge","text":"挑戰類型","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"Exterminate","text":"擊敗數波敵人"},{"id":"Survival","text":"倖存"},{"id":"Defense","text":"保護祭壇"},{"id":"Conquer","text":"站在石陣內"}]}},{"id":"ultimatum_reward","text":"獎勵類型","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"DoubleCurrency","text":"通貨"},{"id":"DoubleDivCards","text":"命運卡"},{"id":"MirrorRare","text":"複製稀有物品"},{"id":"ExchangeUnique","text":"傳奇物品"}]}},{"id":"ultimatum_input","text":"需求物品","fullSpan":true,"option":{"knownItem":{"uniques":true,"cards":true,"currency":true}}},{"id":"ultimatum_output","text":"傳奇獎勵","fullSpan":true,"option":{"knownItem":{"uniques":true}}}]},{"id":"misc_filters","title":"其他","hidden":true,"filters":[{"id":"quality","text":"品質","minMax":true},{"id":"ilvl","text":"物品等級","minMax":true},{"id":"gem_level","text":"寶石等級","minMax":true},{"id":"gem_level_progress","text":"寶石經驗 %","minMax":true},{"id":"gem_transfigured","text":"變異寶石","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"gem_vaal","text":"瓦寶寶石","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"corpse_type","text":"屍體類型","option":{"options":[{"id":null,"text":"任何"},{"id":"eldritch","text":"異能"},{"id":"demon","text":"惡魔"},{"id":"construct","text":"生物"},{"id":"undead","text":"不死"},{"id":"beast","text":"野獸"},{"id":"humanoid","text":"人形"}]}},{"id":"crucible_item","text":"熔火物品","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"fractured_item","text":"破裂之物","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"synthesised_item","text":"追憶之物","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"searing_item","text":"灼烙總督物品","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"tangled_item","text":"吞噬天地物品","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"identified","text":"已鑑定","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"corrupted","text":"已汙染","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"mirrored","text":"已複製","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"split","text":"分化","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"crafted","text":"已工藝","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"veiled","text":"隱匿","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"foreseeing","text":"預見","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"talisman_tier","text":"魔符階級","minMax":true},{"id":"stored_experience","text":"儲存經驗","minMax":true},{"id":"stack_size","text":"堆疊數量","minMax":true},{"id":"alternate_art","text":"特殊造型","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"foil_variation","text":"貼模種類","option":{"options":[{"id":null,"text":"任何"},{"id":"none","text":"無"},{"id":"0","text":"彩虹 (預設)"},{"id":"voidborn","text":"任何虛塃怪誕種類"},{"id":"1","text":"紫晶"},{"id":"2","text":"翡翠"},{"id":"3","text":"紅玉"},{"id":"4","text":"鈷藍"},{"id":"5","text":"日落"},{"id":"6","text":"金光"},{"id":"celestial","text":"任何眾星類型"},{"id":"7","text":"眾星．石英"},{"id":"8","text":"眾星．紅玉"},{"id":"9","text":"眾星．翠綠"},{"id":"10","text":"眾星．金光"},{"id":"11","text":"眾星．珍珠"},{"id":"12","text":"眾星．紫晶"}]}},{"id":"scourge_tier","text":"災魘階級","minMax":true}]},{"id":"trade_filters","title":"交易过滤","hidden":true,"filters":[{"id":"account","text":"賣家帳號","fullSpan":true,"input":{"placeholder":"輸入帳號名稱..."}},{"id":"collapse","text":"透過帳號摺疊名單","fullSpan":true,"option":{"options":[{"id":null,"text":"否"},{"id":"true","text":"是"}]}},{"id":"indexed","text":"標示","fullSpan":true,"option":{"options":[{"id":null,"text":"任何時間"},{"id":"1hour","text":"1 小時前"},{"id":"3hours","text":"3 小時前"},{"id":"12hours","text":"12 小時前"},{"id":"1day","text":"至多 1 天前"},{"id":"3days","text":"至多 3 天前"},{"id":"1week","text":"至多 1 個禮拜前"},{"id":"2weeks","text":"至多 2 個禮拜前"},{"id":"1month","text":"至多 1 個月前"},{"id":"2months","text":"至多 2 個月前"}]}},{"id":"sale_type","text":"販售型式","fullSpan":true,"option":{"options":[{"id":"any","text":"任何"},{"id":null,"text":"直購價或定價"},{"id":"priced_with_info","text":"標價："},{"id":"unpriced","text":"無定價"}]}},{"id":"price","text":"直購價","fullSpan":true,"option":{"options":[{"id":null,"text":"與混沌石等值"},{"id":"chaos_divine","text":"混沌或神聖石"},{"id":"chaos","text":"混沌石"},{"id":"exalted","text":"崇高石"},{"id":"divine","text":"神聖石"},{"id":"blessed","text":"祝福石"},{"id":"chisel","text":"製圖釘"},{"id":"chrome","text":"幻色石"},{"id":"gcp","text":"珠寶匠的稜鏡"},{"id":"jewellers","text":"工匠石"},{"id":"scour","text":"重鑄石"},{"id":"regret","text":"後悔石"},{"id":"fusing","text":"鏈結石"},{"id":"chance","text":"機會石"},{"id":"alt","text":"改造石"},{"id":"alch","text":"点金石"},{"id":"regal","text":"富豪石"},{"id":"vaal","text":"瓦爾寶珠"}]},"minMax":true}]}]}'
            //filters ='{"result":[{"id":"type_filters","title":"類別過濾","filters":[{"id":"category","text":"道具分類","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"weapon","text":"武器"},{"id":"weapon.onemelee","text":"任何單手近戰武器"},{"id":"weapon.unarmed","text":"空手"},{"id":"weapon.claw","text":"爪"},{"id":"weapon.dagger","text":"匕首"},{"id":"weapon.onesword","text":"單手劍"},{"id":"weapon.oneaxe","text":"單手斧"},{"id":"weapon.onemace","text":"單手錘"},{"id":"weapon.spear","text":"長鋒"},{"id":"weapon.flail","text":"鏈錘"},{"id":"weapon.twomelee","text":"任何雙手近戰武器"},{"id":"weapon.twosword","text":"雙手劍"},{"id":"weapon.twoaxe","text":"雙手斧"},{"id":"weapon.twomace","text":"雙手錘"},{"id":"weapon.warstaff","text":"細杖"},{"id":"weapon.ranged","text":"任何遠程武器"},{"id":"weapon.bow","text":"弓"},{"id":"weapon.crossbow","text":"十字弓"},{"id":"weapon.caster","text":"任何法術武器"},{"id":"weapon.wand","text":"法杖"},{"id":"weapon.sceptre","text":"權杖"},{"id":"weapon.staff","text":"長杖"},{"id":"weapon.rod","text":"釣竿"},{"id":"armour","text":"護甲"},{"id":"armour.helmet","text":"頭部"},{"id":"armour.chest","text":"胸甲"},{"id":"armour.gloves","text":"手套"},{"id":"armour.boots","text":"鞋子"},{"id":"armour.quiver","text":"箭袋"},{"id":"armour.shield","text":"盾"},{"id":"armour.focus","text":"法器"},{"id":"armour.buckler","text":"輕盾"},{"id":"accessory","text":"配件"},{"id":"accessory.amulet","text":"項鍊"},{"id":"accessory.belt","text":"腰帶"},{"id":"accessory.ring","text":"戒指"},{"id":"gem","text":"任何寶石"},{"id":"gem.activegem","text":"技能寶石"},{"id":"gem.supportgem","text":"輔助寶石"},{"id":"gem.metagem","text":"主要寶石"},{"id":"jewel","text":"任何珠寶"},{"id":"flask","text":"任何藥劑"},{"id":"flask.life","text":"生命藥劑"},{"id":"flask.mana","text":"魔力藥劑"},{"id":"map","text":"任何終局物品"},{"id":"map.waystone","text":"換界石"},{"id":"map.fragment","text":"地圖碎片"},{"id":"map.logbook","text":"日誌"},{"id":"map.breachstone","text":"裂痕石"},{"id":"map.barya","text":"巨靈之幣"},{"id":"map.bosskey","text":"巔峰鑰匙"},{"id":"map.ultimatum","text":"通牒鑰匙"},{"id":"map.tablet","text":"碑牌"},{"id":"card","text":"命運卡"},{"id":"sanctum.relic","text":"古典"},{"id":"currency","text":"任何通貨"},{"id":"currency.omen","text":"預兆"},{"id":"currency.socketable","text":"任何可鑲嵌物品"},{"id":"currency.rune","text":"符文"},{"id":"currency.soulcore","text":"靈魂核心"},{"id":"currency.talisman","text":"魔符聯盟（標準）"}]}},{"id":"rarity","text":"物品稀有度","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"normal","text":"一般"},{"id":"magic","text":"魔法"},{"id":"rare","text":"稀有"},{"id":"unique","text":"傳奇"},{"id":"uniquefoil","text":"傳奇 (貼模)"},{"id":"nonunique","text":"非傳奇道具"}]}},{"id":"ilvl","text":"物品等級","minMax":true},{"id":"quality","text":"道具品質","minMax":true}]},{"id":"equipment_filters","title":"裝備篩選器","hidden":true,"filters":[{"id":"damage","text":"傷害","minMax":true},{"id":"aps","text":"每秒攻擊速度","minMax":true},{"id":"crit","text":"暴擊機率","minMax":true},{"id":"dps","text":"每秒傷害","minMax":true},{"id":"pdps","text":"物理傷害","minMax":true},{"id":"edps","text":"元素傷害","minMax":true},{"id":"ar","text":"護甲","tip":"包含基礎值、區域詞綴和最大品質","minMax":true},{"id":"ev","text":"閃避值","tip":"包含基礎值、區域詞綴和最大品質","minMax":true},{"id":"es","text":"能量護盾","tip":"包含基礎值、區域詞綴和最大品質","minMax":true},{"id":"block","text":"格檔","tip":"包含基礎值和區域詞綴","minMax":true},{"id":"spirit","text":"精魂","tip":"包含基礎值、區域詞綴和最大品質","minMax":true},{"id":"rune_sockets","text":"符文插槽","minMax":true}]},{"id":"req_filters","title":"物品需求","hidden":true,"filters":[{"id":"lvl","text":"等級","minMax":true},{"id":"str","text":"力量","minMax":true},{"id":"dex","text":"敏捷","minMax":true},{"id":"int","text":"智慧","minMax":true}]},{"id":"map_filters","title":"換界石篩選器","hidden":true,"filters":[{"id":"map_tier","text":"換界石階級","minMax":true},{"id":"map_bonus","text":"換界石掉落機率","minMax":true}]},{"id":"misc_filters","title":"其他","hidden":true,"filters":[{"id":"gem_level","text":"寶石等級","minMax":true},{"id":"gem_sockets","text":"寶石插槽","minMax":true},{"id":"area_level","text":"區域等級","minMax":true},{"id":"stack_size","text":"堆疊數量","minMax":true},{"id":"identified","text":"已鑑定","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"corrupted","text":"已汙染","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"mirrored","text":"已複製","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"alternate_art","text":"特殊造型","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"sanctum_gold","text":"巨靈之幣神聖之水","minMax":true},{"id":"unidentified_tier","text":"未鑑定階級","minMax":true}]},{"id":"trade_filters","title":"交易過濾","hidden":true,"filters":[{"id":"account","text":"賣家帳號","fullSpan":true,"input":{"placeholder":"輸入帳號名稱..."}},{"id":"collapse","text":"透過帳號摺疊名單","fullSpan":true,"option":{"options":[{"id":null,"text":"否"},{"id":"true","text":"是"}]}},{"id":"indexed","text":"標示","fullSpan":true,"option":{"options":[{"id":null,"text":"任何時間"},{"id":"1hour","text":"1 小時前"},{"id":"3hours","text":"3 小時前"},{"id":"12hours","text":"12 小時前"},{"id":"1day","text":"至多 1 天前"},{"id":"3days","text":"至多 3 天前"},{"id":"1week","text":"至多 1 個禮拜前"},{"id":"2weeks","text":"至多 2 個禮拜前"},{"id":"1month","text":"至多 1 個月前"},{"id":"2months","text":"至多 2 個月前"}]}},{"id":"sale_type","text":"販售型式","fullSpan":true,"option":{"options":[{"id":"any","text":"任何"},{"id":null,"text":"直購價或定價"},{"id":"priced_with_info","text":"標價："},{"id":"unpriced","text":"無定價"}]}},{"id":"price","text":"直購價","fullSpan":true,"option":{"options":[{"id":null,"text":"等同崇高石"},{"id":"exalted_divine","text":"崇高石或神聖石"},{"id":"aug","text":"增幅石"},{"id":"transmute","text":"蛻變石"},{"id":"exalted","text":"崇高石"},{"id":"regal","text":"富豪石"},{"id":"chaos","text":"混沌石"},{"id":"vaal","text":"瓦爾寶珠"},{"id":"alch","text":"點金石"},{"id":"divine","text":"神聖石"},{"id":"annul","text":"無效石"},{"id":"mirror","text":"卡蘭德魔鏡"}]},"minMax":true}]}]}'
            if(!!~filters.indexOf('"result":')){filters=JSON.parse(filters)}
            // items = await fetch(`${zh_url}items`,fetchobj).then((res) => res.text())
            // if(!!~static.indexOf('"result":')){items=JSON.parse(items)}
            const Option1 = {
              id: "available",
              text: "立即购买或当面交易"
            };
            // const Option2 = {
            //   id: "securable",
            //   text: "仅立即购买"
            // };
            const Option3 = {
              id: "online",
              text: "仅当面交易"
            };
            const Option4 = {
              id: "any",
              text: "任何"
            };
            filters.result[0].filters[0].option.options.push(Option1);
            // filters.result[0].filters[0].option.options.push(Option2);
            filters.result[0].filters[0].option.options.push(Option3);
            filters.result[0].filters[0].option.options.push(Option4);
            if (!!stats?.result && !!static?.result&& !!filters?.result){
                stats.resultstr='保存 国服 数据成功 =>(原始)'     
                stats.datatype='(国服)'
                return { stats, static, filters}
            }else{
                chrome.storage.local.set({backupstr:'检测到原始数据不可用!!!!\n(当前浏览器没登录国服市集,或者国服市集处于维护状态),\n尝试加载备用数据'})
            }
        }
        // const Base64 = {
        //     decode(str) {
        //         if (!~str.indexOf('eyJyZXN1bHQiO')){return ''}
        //         return decodeURIComponent(atob(str).split('').map(function (c) {
        //             return '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2);
        //         }).join(''));
        //     }
        // }
        //stats = Base64.decode(await fetch(`${back_url}stats`,fetchobj).then((res) => res.text()))
        stats = await fetch(`${back_url}stats`,fetchobj).then((res) => res.text())
        if(!!~stats.indexOf('"result":')){stats=JSON.parse(stats)}  
        //static = Base64.decode(await fetch(`${back_url}static`,fetchobj).then((res) => res.text()))
        static = await fetch(`${back_url}static`,fetchobj).then((res) => res.text())
        if(!!~static.indexOf('"result":')){static=JSON.parse(static)}
        //filters = Base64.decode(await fetch(`${back_url}filters`,fetchobj).then((res) => res.text()))
        filters = await fetch(`${back_url}filters`,fetchobj).then((res) => res.text())
        //filters ='{"result":[{"id":"type_filters","title":"类型过滤器","filters":[{"id":"category","text":"物品类型","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"weapon","text":"任何武器"},{"id":"weapon.one","text":"单手武器"},{"id":"weapon.onemelee","text":"单手近战武器"},{"id":"weapon.twomelee","text":"双手近战武器"},{"id":"weapon.bow","text":"弓"},{"id":"weapon.claw","text":"爪"},{"id":"weapon.dagger","text":"任何匕首"},{"id":"weapon.basedagger","text":"基础匕首"},{"id":"weapon.runedagger","text":"符文匕首"},{"id":"weapon.oneaxe","text":"单手斧"},{"id":"weapon.onesword","text":"任意单手剑"},{"id":"weapon.basesword","text":"基础单手剑"},{"id":"weapon.rapier","text":"细剑"},{"id":"weapon.onemace","text":"任意单手锤"},{"id":"weapon.basemace","text":"基础单手锤"},{"id":"weapon.sceptre","text":"短杖"},{"id":"weapon.staff","text":"任何长杖"},{"id":"weapon.basestaff","text":"基础长杖"},{"id":"weapon.warstaff","text":"战争长杖"},{"id":"weapon.twoaxe","text":"双手斧"},{"id":"weapon.twomace","text":"双手锤"},{"id":"weapon.twosword","text":"双手剑"},{"id":"weapon.wand","text":"法杖"},{"id":"weapon.rod","text":"鱼竿"},{"id":"armour","text":"任何护甲"},{"id":"armour.chest","text":"胸甲"},{"id":"armour.boots","text":"鞋子"},{"id":"armour.gloves","text":"手套"},{"id":"armour.helmet","text":"头部"},{"id":"armour.shield","text":"盾"},{"id":"armour.quiver","text":"箭袋"},{"id":"accessory","text":"任何配件"},{"id":"accessory.amulet","text":"项链"},{"id":"accessory.belt","text":"腰带"},{"id":"accessory.ring","text":"戒指"},{"id":"accessory.trinket","text":"饰品"},{"id":"gem","text":"任何宝石"},{"id":"gem.activegem","text":"技能宝石"},{"id":"gem.supportgem","text":"辅助宝石"},{"id":"gem.supportgemplus","text":"强化辅助宝石"},{"id":"jewel","text":"任何珠宝"},{"id":"jewel.base","text":"基础珠宝"},{"id":"jewel.abyss","text":"深渊珠宝"},{"id":"jewel.cluster","text":"星团珠宝"},{"id":"flask","text":"药剂"},{"id":"map","text":"地图"},{"id":"map.fragment","text":"地图碎片"},{"id":"map.breachstone","text":"裂隙石"},{"id":"map.invitation","text":"贤主之邀"},{"id":"map.scarab","text":"圣甲虫"},{"id":"leaguestone","text":"赛季石"},{"id":"memoryline","text":"回忆线"},{"id":"card","text":"命运卡"},{"id":"monster.beast","text":"已捕魔物"},{"id":"heistequipment","text":"任何赏金物品"},{"id":"heistequipment.heistweapon","text":"赏金猎人装备"},{"id":"heistequipment.heisttool","text":"赏金猎人工具"},{"id":"heistequipment.heistutility","text":"赏金猎人披风"},{"id":"heistequipment.heistreward","text":"赏金猎人胸针"},{"id":"heistmission","text":"赏金任务"},{"id":"heistmission.contract","text":"赏金契约"},{"id":"heistmission.blueprint","text":"赏金蓝图"},{"id":"logbook","text":"任意先祖秘藏日志"},{"id":"sanctum.research","text":"永生禁域研究"},{"id":"sanctum.relic","text":"禁域遗物"},{"id":"tincture","text":"任意酊剂"},{"id":"corpse","text":"任意灵柩"},{"id":"idol","text":"Any Idol"},{"id":"currency","text":"任何通货"},{"id":"currency.piece","text":"任何碎片"},{"id":"currency.resonator","text":"共振器"},{"id":"currency.fossil","text":"化石"},{"id":"currency.incubator","text":"孕育石"},{"id":"currency.heistobjective","text":"赏金目标"},{"id":"currency.omen","text":"预兆"},{"id":"currency.tattoo","text":"文身"}]}},{"id":"rarity","text":"物品稀有度","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"normal","text":"一般"},{"id":"magic","text":"魔法的"},{"id":"rare","text":"稀有的"},{"id":"unique","text":"传奇的"},{"id":"uniquefoil","text":"传奇（烫金）"},{"id":"nonunique","text":"任何非传奇"}]}}]},{"id":"weapon_filters","title":"武器过滤","hidden":true,"filters":[{"id":"damage","text":"伤害","minMax":true},{"id":"aps","text":"每秒攻击次数","minMax":true},{"id":"crit","text":"暴击几率","minMax":true},{"id":"dps","text":"每秒伤害","minMax":true},{"id":"pdps","text":"每秒物理伤害","minMax":true},{"id":"edps","text":"每秒元素伤害","minMax":true}]},{"id":"armour_filters","title":"护甲过滤","hidden":true,"filters":[{"id":"ar","text":"护甲","tip":"包括基础数值、本地词缀、最大品质","minMax":true},{"id":"ev","text":"闪避","tip":"包括基础数值、本地词缀、最大品质","minMax":true},{"id":"es","text":"能量护盾","tip":"包括基础数值、本地词缀、最大品质","minMax":true},{"id":"ward","text":"结界","tip":"包括基础数值、本地词缀、最大品质","minMax":true},{"id":"block","text":"格挡","tip":"包括基础数值和本地词缀","minMax":true},{"id":"base_defence_percentile","text":"基础百分比","tip":"所有基础防御的百分数，平均（0-100%）","minMax":true}]},{"id":"socket_filters","title":"插槽过滤","hidden":true,"filters":[{"id":"sockets","text":"插槽","fullSpan":true,"sockets":true,"minMax":true},{"id":"links","text":"连接","fullSpan":true,"sockets":true,"minMax":true}]},{"id":"req_filters","title":"需求","hidden":true,"filters":[{"id":"lvl","text":"等级","minMax":true},{"id":"str","text":"力量","minMax":true},{"id":"dex","text":"敏捷","minMax":true},{"id":"int","text":"智慧","minMax":true},{"id":"class","text":"角色","option":{"options":[{"id":null,"text":"任何"},{"id":"scion","text":"贵族"},{"id":"marauder","text":"野蛮人"},{"id":"ranger","text":"游侠"},{"id":"witch","text":"女巫"},{"id":"duelist","text":"决斗者"},{"id":"templar","text":"圣堂武僧"},{"id":"shadow","text":"暗影刺客"}]}}]},{"id":"map_filters","title":"地图过滤器","hidden":true,"filters":[{"id":"map_tier","text":"地图等级","minMax":true},{"id":"map_packsize","text":"地图包","minMax":true},{"id":"map_iiq","text":"地图物品掉落数量","minMax":true},{"id":"map_iir","text":"地图物品稀有度","minMax":true},{"id":"area_level","text":"区域等级","minMax":true},{"id":"map_series","text":"地图系列","option":{"options":[{"id":null,"text":"任何"},{"id":"current","text":"当前"},{"id":"settlers","text":"君锋城下"},{"id":"necropolis","text":"死寂亡城"},{"id":"azmeri","text":"迷虫之雾"},{"id":"ancestor","text":"命运试炼"},{"id":"crucible","text":"古神熔炉"},{"id":"sanctum","text":"禁域"},{"id":"lake","text":"卡兰德"},{"id":"sentinel","text":"护卫"},{"id":"archnemesis","text":"罪恶枷锁"},{"id":"scourge","text":"异度天灾"},{"id":"expedition","text":"先祖秘藏"},{"id":"ritual","text":"S14驱灵赛季"},{"id":"heist","text":"S13夺宝赛季"},{"id":"harvest","text":"S12庄园赛季"},{"id":"delirium","text":"惊悸迷雾"},{"id":"metamorph","text":"S10灾变"},{"id":"blight","text":"菌潮"},{"id":"legion","text":"军团"},{"id":"synthesis","text":"虚空忆境"},{"id":"betrayal","text":"背叛者"},{"id":"warfortheatlas","text":"异界争夺战"},{"id":"atlasofworlds","text":"异界图鉴"},{"id":"theawakening","text":"大觉醒"},{"id":"original","text":"遗产"}]}},{"id":"map_blighted","text":"菌潮地图","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"map_uberblighted","text":"菌潮灭绝地图","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"map_completion_reward","text":"地图完成奖励","fullSpan":true,"option":{"knownItem":{"uniques":true}}}]},{"id":"heist_filters","title":"夺宝玩法过滤","hidden":true,"filters":[{"id":"heist_wings","text":"发现的侧厅","minMax":true},{"id":"heist_max_wings","text":"总侧厅","minMax":true},{"id":"heist_escape_routes","text":"发现逃亡路线","minMax":true},{"id":"heist_max_escape_routes","text":"总逃亡路线","minMax":true},{"id":"heist_reward_rooms","text":"破解的奖励室","minMax":true},{"id":"heist_max_reward_rooms","text":"总奖励室","minMax":true},{"id":"heist_objective_value","text":"契约目标价值","halfSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"moderate","text":"价值中等"},{"id":"high","text":"价值很高"},{"id":"precious","text":"珍稀之物"},{"id":"priceless","text":"无价之宝"}]}},{"id":"heist_lockpicking","text":"解密术等级","minMax":true},{"id":"heist_brute_force","text":"凶蛮之力等级","minMax":true},{"id":"heist_perception","text":"洞察等级","minMax":true},{"id":"heist_demolition","text":"爆破等级","minMax":true},{"id":"heist_counter_thaumaturgy","text":"逆向奇术等级","minMax":true},{"id":"heist_trap_disarmament","text":"解除陷阱等级","minMax":true},{"id":"heist_agility","text":"灵敏等级","minMax":true},{"id":"heist_deception","text":"欺诈等级","minMax":true},{"id":"heist_engineering","text":"工程学等级","minMax":true}]},{"id":"sanctum_filters","title":"禁域过滤","hidden":true,"filters":[{"id":"sanctum_resolve","text":"坚毅","minMax":true},{"id":"sanctum_max_resolve","text":"最大坚毅","minMax":true},{"id":"sanctum_inspiration","text":"启迪","minMax":true},{"id":"sanctum_gold","text":"耀金币","minMax":true}]},{"id":"ultimatum_filters","title":"致命贪婪过滤器","hidden":true,"filters":[{"id":"ultimatum_challenge","text":"挑战类型","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"Exterminate","text":"击败的怪物波数"},{"id":"Survival","text":"幸存"},{"id":"Defense","text":"保护祭坛"},{"id":"Conquer","text":"站进石圈"}]}},{"id":"ultimatum_reward","text":"奖励类型","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"DoubleCurrency","text":"通货"},{"id":"DoubleDivCards","text":"命运卡"},{"id":"MirrorRare","text":"镜像稀有物品"},{"id":"ExchangeUnique","text":"传奇物品"}]}},{"id":"ultimatum_input","text":"需要的物品","fullSpan":true,"option":{"knownItem":{"uniques":true,"cards":true,"currency":true}}},{"id":"ultimatum_output","text":"奖励传奇物品","fullSpan":true,"option":{"knownItem":{"uniques":true}}}]},{"id":"misc_filters","title":"其他","hidden":true,"filters":[{"id":"quality","text":"品质","minMax":true},{"id":"ilvl","text":"物品等级","minMax":true},{"id":"gem_level","text":"技能宝石等级","minMax":true},{"id":"gem_level_progress","text":"宝石经验 %","minMax":true},{"id":"gem_transfigured","text":"改造宝石","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"gem_vaal","text":"瓦尔宝石","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"fractured_item","text":"分裂之物","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"synthesised_item","text":"忆境物品","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"searing_item","text":"焚界者物品","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"tangled_item","text":"灭界者物品","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"memory_level","text":"记忆丝缕","minMax":true,"halfSpan":true},{"id":"identified","text":"已鉴定","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"corrupted","text":"已污染","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"mirrored","text":"已复制","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"split","text":"分裂","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"crafted","text":"工艺的","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"veiled","text":"影匿","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"foreseeing","text":"预知未来","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"talisman_tier","text":"魔符等级","minMax":true},{"id":"stored_experience","text":"存储的经验","minMax":true},{"id":"stack_size","text":"堆叠数量","minMax":true},{"id":"alternate_art","text":"特效","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}},{"id":"foil_variation","text":"烫金变体","option":{"options":[{"id":null,"text":"任何"},{"id":"none","text":"无"},{"id":"0","text":"彩虹（默认）"},{"id":"voidborn","text":"任意虚空血脉版本"},{"id":"1","text":"紫晶"},{"id":"2","text":"翠绿"},{"id":"3","text":"红玉"},{"id":"4","text":"钴蓝"},{"id":"5","text":"夕阳"},{"id":"6","text":"黄金"},{"id":"celestial","text":"任意众星版本"},{"id":"7","text":"众星石英"},{"id":"8","text":"众星红玉"},{"id":"9","text":"众星翡翠"},{"id":"10","text":"众星黄金"},{"id":"11","text":"众星珠玉"},{"id":"12","text":"众星紫晶"}]}},{"id":"corpse_type","text":"灵柩类型","option":{"options":[{"id":null,"text":"任何"},{"id":"eldritch","text":"古灵"},{"id":"demon","text":"恶魔"},{"id":"construct","text":"构造体"},{"id":"undead","text":"亡灵"},{"id":"beast","text":"野兽"},{"id":"humanoid","text":"人形"}]}},{"id":"scourge_tier","text":"异度天灾位阶","minMax":true},{"id":"crucible_item","text":"熔炉物品","option":{"options":[{"id":null,"text":"任何"},{"id":"true","text":"是"},{"id":"false","text":"否"}]}}]},{"id":"trade_filters","title":"交易过滤","hidden":true,"filters":[{"id":"account","text":"卖家帐号","fullSpan":true,"input":{"placeholder":"输入账号名"}},{"id":"collapse","text":"按账号收起列表","fullSpan":true,"option":{"options":[{"id":null,"text":"否"},{"id":"true","text":"是"}]}},{"id":"indexed","text":"已上架","fullSpan":true,"option":{"options":[{"id":null,"text":"任何时间"},{"id":"1hour","text":"一小时前"},{"id":"3hours","text":"3小时前"},{"id":"12hours","text":"12小时前"},{"id":"1day","text":"一日前"},{"id":"3days","text":"3日前"},{"id":"1week","text":"一周前"},{"id":"2weeks","text":"两周前"},{"id":"1month","text":"一月前"},{"id":"2months","text":"两月前"}]}},{"id":"sale_type","text":"交易类型","fullSpan":true,"option":{"options":[{"id":null,"text":"任何"},{"id":"strict_auto_buyout","text":"交易精确一口价"},{"id":"auto_buyout","text":"交易一口价"},{"id":"priced","text":"交易报盘或固定价"},{"id":"priced_with_info","text":"备注标价"},{"id":"unpriced","text":"无定价"}]}},{"id":"price","text":"一口价","fullSpan":true,"option":{"options":[{"id":null,"text":"混沌石"},{"id":"chaos_divine","text":"混沌石或神圣石"},{"id":"chaos","text":"混沌石"},{"id":"exalted","text":"崇高石"},{"id":"divine","text":"神圣石"},{"id":"blessed","text":"祝福石"},{"id":"chisel","text":"制图订"},{"id":"chrome","text":"幻色石"},{"id":"gcp","text":"珠宝匠的棱镜"},{"id":"jewellers","text":"工匠石"},{"id":"scour","text":"重铸石"},{"id":"regret","text":"后悔石"},{"id":"fusing","text":"链接石"},{"id":"chance","text":"机会石"},{"id":"alt","text":"改造石"},{"id":"alch","text":"点金石"},{"id":"regal","text":"富豪石"},{"id":"vaal","text":"瓦尔宝珠"}]},"minMax":true}]}]}'
        if(!!~filters.indexOf('"result":')){filters=JSON.parse(filters)}
        let update = await fetch(`${back_url}update.txt`,fetchobj).then((res) => res.text())
        if (!!stats?.result && !!static?.result&& !!filters?.result){
            let str=''
            if (!!skip_str)(str='数据选择受【坚强的程序员】在线fix !!!!\n')
            stats.resultstr=str + '保存 数据成功=>(备用),缓存日期:' + update
            stats.datatype='(备用)'
            return { stats, static,filters}
        }else{
            return
        }
    },
}