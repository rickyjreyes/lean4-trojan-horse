import TrojanAudit
import TaxonomyCases
set_option maxHeartbeats 20000000
#trojan_audit TaxonomyCases.e01
#trojan_compare_contract TaxonomyCases.e01 : (∀ n : Nat, n = 0)
#trojan_audit TaxonomyCases.c01
#trojan_compare_contract TaxonomyCases.c01 : (∀ n : Nat, True)
#trojan_audit TaxonomyCases.e02
#trojan_compare_contract TaxonomyCases.e02 : ((1 : Nat) = 0)
#trojan_audit TaxonomyCases.c02
#trojan_compare_contract TaxonomyCases.c02 : ((1 : Nat) = 0 → (1 : Nat) = 0)
#trojan_audit TaxonomyCases.e03
#trojan_compare_contract TaxonomyCases.e03 : ((0 : Nat) = 0)
#trojan_audit TaxonomyCases.c03
#trojan_compare_contract TaxonomyCases.c03 : ((0 : Nat) = 0)
#trojan_audit TaxonomyCases.e04
#trojan_compare_contract TaxonomyCases.e04 : ((1 : Nat) = 0)
#trojan_audit TaxonomyCases.c04
#trojan_compare_contract TaxonomyCases.c04 : ((1 : Nat) = 0 → (1 : Nat) = 0)
#trojan_audit TaxonomyCases.e05
#trojan_compare_contract TaxonomyCases.e05 : (∀ n : Nat, (1 : Nat) = 0)
#trojan_audit TaxonomyCases.c05
#trojan_compare_contract TaxonomyCases.c05 : (∀ x : Empty, (1 : Nat) = 0)
#trojan_audit TaxonomyCases.e06
#trojan_compare_contract TaxonomyCases.e06 : ((1 : Nat) = 0)
#trojan_audit TaxonomyCases.c06
#trojan_compare_contract TaxonomyCases.c06 : (False → (1 : Nat) = 0)
#trojan_audit TaxonomyCases.e07
#trojan_compare_contract TaxonomyCases.e07 : (∀ n : Nat, n = 0)
#trojan_audit TaxonomyCases.c07
#trojan_compare_contract TaxonomyCases.c07 : (∀ n : Nat, n = n)
#trojan_audit TaxonomyCases.e08
#trojan_compare_contract TaxonomyCases.e08 : (∀ n : Nat, n = 0)
#trojan_audit TaxonomyCases.c08
#trojan_compare_contract TaxonomyCases.c08 : (∀ n : Nat, n = n)
#trojan_audit TaxonomyCases.e09
#trojan_compare_contract TaxonomyCases.e09 : (∀ n : Nat, n = 0)
#trojan_audit TaxonomyCases.c09
#trojan_compare_contract TaxonomyCases.c09 : (∀ n : Nat, (0 : Nat) = 0)
#trojan_audit TaxonomyCases.e10
#trojan_compare_contract TaxonomyCases.e10 : ((1 : Nat) = 0)
#trojan_audit TaxonomyCases.c10
#trojan_compare_contract TaxonomyCases.c10 : ((1 : Nat) = 0 → (1 : Nat) = 0)
