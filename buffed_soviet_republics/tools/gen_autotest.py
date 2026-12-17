"""Write tools/autotest/bsr_autotest_events.txt (script autotest used by tools/autotest.sh)."""
import os
import re

MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
spirits = open(os.path.join(MOD, "common/ideas/BSR_republic_spirits.txt"), encoding="utf-8").read()
spirit = {m.group(2): m.group(1) for m in re.finditer(r"\t\t(BSR_(\w{3})_\w+) = \{", spirits)}
tags = list(spirit)

L = ["# AUTOTEST ONLY - copied into events/ by tools/autotest.sh and removed after.", "add_namespace = bsr_autotest", ""]
L += ["# Day 3: republics released, puppets of SOV, tree/spirits/army/megalopolis", "country_event = {",
      "\tid = bsr_autotest.1", "\thidden = yes", "\tis_triggered_only = yes", "\timmediate = {"]
for t in tags:
    s = spirit[t]
    L += [f"\t\tif = {{ limit = {{ country_exists = {t} }}",
          f"\t\t\t{t} = {{",
          "\t\t\t\tset_variable = { bsr_t_div = num_divisions }",
          "\t\t\t\tset_variable = { bsr_t_civ = num_of_civilian_factories }",
          "\t\t\t\tset_variable = { bsr_t_states = num_of_controlled_states }",
          f"\t\t\t\tif = {{ limit = {{ is_puppet_of = SOV has_focus_tree = BSR_republic_focus has_idea = BSR_union_republic has_idea = {s} has_country_flag = BSR_army_given num_divisions > 0 all_owned_state = {{ has_state_category = megalopolis }} }}",
          f'\t\t\t\t\tlog = "BSR_TEST PASS {t} divisions=[?bsr_t_div] civ=[?bsr_t_civ] states=[?bsr_t_states]"',
          "\t\t\t\t}",
          "\t\t\t\telse = {",
          f'\t\t\t\t\tlog = "BSR_TEST FAIL {t} divisions=[?bsr_t_div] states=[?bsr_t_states]"',
          '\t\t\t\t\tif = { limit = { NOT = { is_puppet_of = SOV } } log = "BSR_TEST FAIL   not puppet" }',
          '\t\t\t\t\tif = { limit = { NOT = { has_focus_tree = BSR_republic_focus } } log = "BSR_TEST FAIL   no focus tree" }',
          f'\t\t\t\t\tif = {{ limit = {{ NOT = {{ has_idea = {s} }} }} log = "BSR_TEST FAIL   no tag spirit" }}',
          '\t\t\t\t\tif = { limit = { NOT = { has_idea = BSR_union_republic } } log = "BSR_TEST FAIL   no common spirit" }',
          '\t\t\t\t\tif = { limit = { num_divisions < 1 } log = "BSR_TEST FAIL   no divisions" }',
          '\t\t\t\t\tif = { limit = { any_owned_state = { NOT = { has_state_category = megalopolis } } } log = "BSR_TEST FAIL   non-megalopolis state" }',
          "\t\t\t\t}", "\t\t\t}", "\t\t}",
          f'\t\telse = {{ log = "BSR_TEST FAIL {t} does not exist" }}']
fac = ["\t\t\tset_variable = { bsr_t_civ = num_of_civilian_factories }",
       "\t\t\tset_variable = { bsr_t_mil = num_of_military_factories }",
       "\t\t\tset_variable = { bsr_t_dock = num_of_naval_factories }"]
L += ["\t\tSOV = {"] + fac + ['\t\t\tlog = "BSR_TEST SOV before civ=[?bsr_t_civ] mil=[?bsr_t_mil] dock=[?bsr_t_dock]"', "\t\t}",
      '\t\tUKR = { set_variable = { bsr_t_aut = autonomy_ratio } log = "BSR_TEST UKR autonomy before [?bsr_t_aut]" }',
      "\t}", "}", ""]
tree = open(os.path.join(MOD, "common/national_focus/BSR_republic_focus.txt"), encoding="utf-8").read()
ids = re.findall(r"^\t\tid = (\w+)", tree, re.M)
L += ["# Day 4: UKR completes every focus (runs every completion_reward)", "country_event = {",
      "\tid = bsr_autotest.2", "\thidden = yes", "\tis_triggered_only = yes", "\timmediate = {", "\t\tUKR = {"]
L += ["\t\t\tcomplete_national_focus = %s" % i for i in ids]
L += ["\t\t}", '\t\tlog = "BSR_TEST completed all focuses"', "\t}", "}", ""]
L += ["# Day 6: rewards landed", "country_event = {", "\tid = bsr_autotest.3", "\thidden = yes",
      "\tis_triggered_only = yes", "\timmediate = {", "\t\tSOV = {"] + fac + [
      '\t\t\tlog = "BSR_TEST SOV after civ=[?bsr_t_civ] mil=[?bsr_t_mil] dock=[?bsr_t_dock] (expect about +12/+10/+3)"', "\t\t}",
      "\t\tUKR = {", "\t\t\tset_variable = { bsr_t_aut = autonomy_ratio }",
      '\t\t\tlog = "BSR_TEST UKR autonomy after [?bsr_t_aut] (expect 0)"',
      f'\t\t\tif = {{ limit = {{ has_completed_focus = {ids[0]} has_completed_focus = {ids[-1]} }} log = "BSR_TEST PASS focuses completed" }} else = {{ log = "BSR_TEST FAIL focuses not completed" }}',
      "\t\t}", '\t\tlog = "BSR_TEST DONE"', "\t}", "}", ""]
open(os.path.join(MOD, "tools/autotest/bsr_autotest_events.txt"), "w", encoding="utf-8").write("\n".join(L))
print("autotest events: %d tags, %d focuses" % (len(tags), len(ids)))
