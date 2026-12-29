echo "Antes da instalação:" && tree -n $HOME/.config/systemd
cp -v ./data/config/alternador.service $HOME/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable alternador.service
systemctl --user start alternador.service
echo "Depois de instalado:" && tree -n $HOME/.config/systemd
