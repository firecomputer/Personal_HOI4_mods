# ACA：自动建筑助手 | Automatic Construction Assistant

基于 Steam 创意工坊项目 `3763840368` 制作的独立自动化分支。公开发布或上传前请先取得原作者许可。

## 中文

### v1.26 自动规划规则

- 点击“开始自动化建设”后先显示完整说明事件；选择民工长期、民工短期或军工模式后，ACA 才开始自动选地、加单和补位。
- 启用后每天检查余量，每 30 天重新读取全国与地区建造修正并完整重算；决议可随时重开说明事件或直接切换三种模式。
- 施工线按当前可用于建设的民工计算，每 15 民工一线；ACA 全国总队列硬上限为`施工线数 + 1 座预备建筑`。
- 长期民工、短期民工和军工被视为三个独立模式。每次实际切换都会自动释放上一模式的建筑与路线追踪，然后立即完整重算和补位，不再需要额外点击“误删建筑后恢复队列”。
- 游戏脚本无法获知玩家是否真的删除了旧建筑，也无法撤销游戏队列。因此切换时仍在施工的旧模式建筑会保留并停止计入 ACA 上限；若没有先删除，它们可能和新模式建筑短暂并存。
- 新增可见决议“误删建筑后恢复队列”：保留当前模式，清除失效的基建、民工、军工及路线追踪，然后立即完整重算并补位；不会删除仍在游戏施工队列中的建筑。
- 预备位不再强制造厂，而是和普通施工线使用同一套全国优化算法。
- 民工模式提供 180 天短期规划和 1000 天长期规划，默认使用长期模式。
- 对每个玩家拥有、控制且为核心的地区，算法枚举从当前基建到 5 级的全部路线，包括“一次连续补满目标基建后再造厂”。
- 每条路线按期限内的`累计可用民工天数`计分。基建造成的早期投产损失会被完整扣除；长期模式按当前工业科技再提升两档估算未来槽位，并要求路线在1000天内超过直接造厂。
- 全国选址不再直接比较地区全部剩余槽位的总收益。下一座民工以实际投产速度为基础，基建方案只增加“路线相对直造的收益 ÷ 本次规划槽位数”，因此不会单纯因为某州槽位更多就优先选择它。
- 国家、科技、地区、建筑专属、现有基建以及水坝等地区建造 BUFF 都会进入计算。短期模式只使用当前真实槽位；长期模式最多预计后续两档工业科技槽位，并在科技实际解锁后才加入对应民工。
- 同时施工的基建约占全国施工线的三分之一，并始终至少保留一条造厂线；只有一条施工线时不修基建。
- 一旦采用基建路线，ACA 会保存目标等级、最低回本民工数和固定期限；实际每次只加入 1 级基建，连续完成目标后再逐座补齐回本民工。
- 每月重算会更新未开始路线和全国排序，但不会重置已经开工的路线，避免基建投到一半被废弃。
- 军工模式综合全部当前建造 BUFF 和现有基建评分，但绝不新建或升级基建，只直接建设军工。
- 所有地块默认允许自动基建；可用绿色/红色地块决议禁止或恢复。禁止时会清除尚未入队的路线后续步骤，游戏队列中已经存在的建筑无法由脚本撤销。
- “立即完整重算”会刷新全国方案；“误删建筑后恢复队列”专门处理玩家手动删除 ACA 建筑后旧追踪仍占队列上限的问题。
- 默认关闭建筑加入施工队列时的 `construction` 提示音；其他声音不受影响，安装后需完全重启游戏。

### 为什么不会一直铺基建

当前算法直接比较同一期限内可实际投入使用的民工总天数：基建越多，第一座民工越晚，机会成本越高。长期模式即使预计两档科技槽位，也必须在1000天内超过直造；全国基建施工线还有约三分之一的上限，因此不会让全部施工队同时铺路。

### 使用方法

1. 在决议栏点击“开始自动化建设（查看说明并选择模式）”。
2. 阅读说明事件，并选择民工长期、民工短期或军工模式。
3. 启用后可通过决议随时切换三种模式或重开完整说明。
4. 不要同时启用原版 OGAS 与 ACA。

### 兼容性

- 目标版本：HOI4 `1.19.*`，不需要 DLC。
- 原版费用：基建 / 民工 / 军工为 `6000 / 10800 / 7200`，基建上限为 5。
- 通常兼容保留原版建筑、槽位和建造修正接口的 MOD。

## English

### v1.26 Automation Rules

- Start Automatic Construction first opens a full guide. ACA begins only after Long-Term Civilian, Short-Term Civilian, or Military mode is selected in that event.
- Once enabled, it audits capacity daily and fully refreshes national/state modifiers every 30 days. Decisions can reopen the guide or switch directly among all three modes.
- One construction line is estimated per 15 available civilian factories. The total ACA queue is capped at `lines + 1 reserve building`.
- Long Civilian, Short Civilian, and Military are three distinct modes. Every actual switch releases the previous mode's building and route tracking, then fully recalculates and refills without requiring the recovery decision.
- HOI4 scripts cannot tell whether the player really deleted an old queue entry and cannot cancel it. Surviving old-mode buildings remain but stop counting toward ACA's cap, so they may briefly coexist with the new mode if not deleted first.
- The visible Recover After Deleted Construction decision preserves the active mode, clears stale infrastructure, civilian, military, and route tracking, then fully recalculates and refills immediately. It does not delete buildings that remain in the game queue.
- The reserve uses the same national optimizer as real lines and is no longer forced to be a factory.
- Civilian mode offers a 180-day short-term horizon and a 1000-day long-term horizon. Long-term is the default.
- Every eligible owned, controlled core state is evaluated at every infrastructure target from its current level through level 5, including complete infrastructure-first routes.
- Routes are scored by cumulative usable civilian-factory days inside the horizon. Long-term mode projects slots from two further industry-tech tiers and still requires infrastructure to beat direct construction inside 1000 days.
- National placement ranks the next civilian factory by completion value; infrastructure adds only its route gain averaged across the slot budget used by that plan, eliminating raw free-slot-count bias.
- National, technology, state, building-specific, existing-infrastructure, dam, and other state construction modifiers are included. Short-term mode uses current real slots; long-term mode waits for projected slots to unlock before queuing their factories.
- Concurrent infrastructure is limited to roughly one third of construction lines, always preserving at least one factory line. A one-line country never starts infrastructure.
- A selected route stores its target, minimum repayment factories, and fixed deadline. ACA physically queues one infrastructure level at a time, finishes the target, then builds the required civilian factories.
- Monthly replanning updates unstarted choices and national rankings without resetting routes already underway.
- Military mode scores all current modifiers and existing infrastructure, but never builds infrastructure; it directly builds arms factories.
- State controls may forbid or restore automatic infrastructure. Forbidding a state discards unqueued route steps, but scripts cannot cancel buildings already present in the game queue.
- The global construction-queue sound is muted; other audio is unchanged. Restart the game after installing.

### Validation

```powershell
.\tests\validate_auto_mode.ps1
.\tests\validate_industrial_planner.ps1
.\tests\audit_compatibility.ps1 -ModRoot .
```
