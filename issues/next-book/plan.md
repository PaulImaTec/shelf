# next-book

## 1. My rule
- only one book at status reading return the book with status reading if there is one 
- if no is status reading return the book thats waiting the longest and has status to-read max(now - added_at)
- if added_at is equal choose the highest id 
## 2. The alternative I rejected
Earliest added time, then first among the tied entries (tradeoff: For this notebook, that reverses the intended order within the batch.)
## 3. What it should answer (written before building)
Kindred
The Fifth Season
Piranesi
## 4. What came out
python3 -m shelf next
Continue reading Kindred.
python3 -m shelf finish 2
Finished #2 [done] Kindred by Octavia E. Butler
Next up is The Fifth Season.
python3 -m shelf next
Next up is The Fifth Season.
 ython3 -m shelf finish 9
Finished #9 [done] The Fifth Season by N. K. Jemisin
Next up is Piranesi.
python3 -m shelf next
Next up is Piranesi.
python3 -m shelf finish 8
Finished #8 [done] Piranesi by Susanna Clarke
Next up is A Psalm for the Wild-Built.
