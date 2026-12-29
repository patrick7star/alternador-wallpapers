echo -e "\nAtualmente:" && tree $HOME/.config/systemd
systemctl --user stop alternador.service
systemctl --user disable alternador.service
rm -v ~/.config/systemd/user/alternador.service 
echo "Após desinstalar:" && tree $HOME/.config/systemd
