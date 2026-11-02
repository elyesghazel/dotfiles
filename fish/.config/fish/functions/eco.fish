function eco --description 'Set power profile to balanced'
    busctl set-property net.hadess.PowerProfiles /net/hadess/PowerProfiles net.hadess.PowerProfiles ActiveProfile s balanced
    and tuned-adm active
end
