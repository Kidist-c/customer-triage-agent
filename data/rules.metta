(= (refund-terms $c) (match &kb (, (customer $c plan $p) (plan $p refund-days $d)) ($p $d)))
(= (fix-for $w) (match &kb (, (symptom $w $i) (known-issue $i $t)) $t))