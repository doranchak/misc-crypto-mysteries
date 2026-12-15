from lw import E, shifts, dec
print('42570..42575 entries:', [E(r) for r in range(42570,42576)])
print('42750 entries (Part II typo?):', [E(r) for r in range(42750,42753)])
print('42570 run of +102: ', [E(r+1)-E(r) for r in range(42570,42590)])
print('Fig1 42599..42604:', [(r,E(r),(E(r)%100)%26) for r in range(42599,42605)])
# LC-1 INTELLIGENT at position 51 (group 11)
N=62625
print('LC1 S51..S61:', [E(N+50+i)%100 for i in range(11)], 'shifts', [ (E(N+50+i)%100)%26 for i in range(11)])
# Borodino challenge: Wilson's COMMANDER at 61
N=24681
print('Borodino S61..S69:', [E(N+60+i)%100 for i in range(9)])
print('Borodino Delta 53..69:', [(E(N+i)-E(N+i-1))%100 for i in range(53,69)])
print('first entry E(24681)=',E(24681),' last entry E(%d)='%(24681+378),E(24681+378))
