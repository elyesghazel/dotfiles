function turbo --description 'Set power profile to performance'
    busctl set-property net.hadess.PowerProfiles /net/hadess/PowerProfiles net.hadess.PowerProfiles ActiveProfile s performance
    and tuned-adm active
end
