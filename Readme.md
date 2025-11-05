# readme
## A short history: 

This is the public version of my stock analysis project on which I worked from 2021 until 2025. Originally designed to be a bigger website with public access featuring user content, subscriptions etc, it became a personal project that I used to make investment decisions using the dashboard:
![Filter](screens_from_prod/Filter.JPG)


It all started with the [European Factor Screener](https://github.com/JonathanWillnow/european_factor_stockpicking_screener), which I wrote for a course at my university on 2021. While it already was able to fetch financial and pricing information for all stocks, it was limited to europe and implemented the Fama-French 5 Factor Model. Results were displayed in a Dash app on Heroku.

After I cleaned up this work and submitted it, I started to enhance the porject to cover more stocks. Soon, I wanted more automatization, as I still had to fetch the stocks manually. Hence, I build a full Flask Web Application arround it before deploying it via an AWS EC-2 instance. From 2022 onwards, I automatically fetched the data and calculated scores for ~7500 stocks daily. 

As next step, I improved the rather primitive looking dashboard, using jscript components. During this time, I also though about outsourcing the dasboard to Flutter for which I build an API (retired). Finally, I was happy with the look and feel, but wanted to improve the automatic screening. I took inspiratioon from the [High-Growth Investing Screener](https://aktien.guide/?strategy=hgi) and implemented together with a friend a similar score, which is live since 2023.

2024 was the year of refactoring, maintaining and improving the website, for instance with better and more rganular logging or improving computing resources on AWS. At the end of 2024 / early 2025 I decided to discountinue the project because of missing time and other smaller projects. Since then, I am running the project occasionally to screen the market for undervalued stocks using the tools i build.

## Notes:

<b>Please note that parts of the project are missing as the files are either to large or contain sensitive informations such as logs and keys</b>. Moreover, the internal database which contains the universe of stocks the project is able to fecth (~7500) is missing.

Remined of this...
... to run the website which contains the dashboard: 
`python run.py`

... to run screening wich fetches financial & price information from yahoo finance (using yfinance) for all stocks in the database: 
`python screen.py`

... to further enhance the fetched data by screening finanzen.net and calculating the "Beste Aktien Qualitäts Score": 
`python baqs.py`


## (Messy) Notes from the development - Run on AWS

### Running with tmux:
Use the tmux commands to create a new session. This is where your application will run live. In the command below, I used “mytestapp” to name the tmux session, but you can name it however you would like.

`tmux new -s mytestapp`
After running this command, you will be redirected to the “mytestapp” tmux session. Now that you have your application on the EC2 server, install the requirements for your application.

I created a tmux session for the testing of the screening, called *screener*
attach to it via `tmux attach -t screener `

`gunicorn3 run:app`
Press Ctrl B and type `:detach` on your keyboard to leave the tmux session running in the background. You will see the following output in your terminal:
[detached (from session mytestapp)]
If you need to make changes to your application for some reason or stop the session, enter the command below to reattach to the “mytestapp” session.
`tmux attach -t mytestapp `
Once again, when you are ready to leave the tmux session to do it’s work, press Ctrl B and press D on your keyboard. If for some reason, you want to kill the session, press Ctrl D while inside the tmux session instead.
`tmux ls`

### Running with supervisor
`sudo apt install supervisor`
Create the supervisor file and configure the logfiles (mkdir, sudo touch, etc):
`sudo nano /etc/supervisor/conf.d/flaskapp.conf`
Start the supervisor process:
`sudo supervisorctl reload`

All the screening is also done via supervisor. We just have to add new processes in /etc/supervisor/conf.d/..... Before we start theem with crontab, we nee to reread and update supervisorctl with
`sudo supervisorctl reread`
`sudo supervisorctl update`


## Logging
### Tailed Logging / Live logging
`sudo tail -f /var/log/nginx/access.log`

### Sort by IP Adresses:
`sudo awk '{print $1}' /var/log/nginx/access.log | sort | uniq -c | sort -nr `
### Reset the logfile to 0 entries:
`sudo truncate --size 0 /var/log/nginx/access.log`

### Colored Logging (alredy installed)
`sudo apt-get install grc`
`sudo grc tail -f /var/log/nginx/access.log `

### Using lnav to search through errors and warnings
`lnav /var/log/nginx/access.log` 


# systemd daemon

list processes:

`systemctl list-timers --all`

list specific process:

`systemctl list-timers --all | grep myscript`

list logs:

`journalctl -u myscript.service --since "2025-04-22"`



## TLS Certificate & Domain
Easy (free) tls certificate that requires domain: https://certbot.eff.org/instructions?ws=nginx&os=ubuntufocal
Also, refer to Correy Schäfer´s Tutorials on Python Flask.

## Launch website on AWS ec2:
https://www.twilio.com/blog/deploy-flask-python-app-aws

## Using nginx
https://medium.com/@prithvishetty/deploying-multiple-python-3-flask-apps-to-aws-using-nginx-d78e9477f96d
Install tmux in order to open and use multiple windows within a session. This helps you run the app in the background instead of the forefront, even when you disconnect from the ubuntu shell. The session exists so that you can go back and make changes to the deployed code whenever you want.
`sudo apt update`
`sudo apt install python3 python3-pip tmux htop`

After a Change or general stop of the app on AWS, you get a new IP Adress for the app! So you have to change the settings in
` sudo nano /etc/nginx/sites-enabled/flaskapp`

## Transfer your project files to remote host
I used github with an deploy key. Deploy key is local on Jonathans laptop.
## Deploy the application on EC instance
Right now we are not using an venv on the AWS instance, this could coause errors later!

`sudo apt isntall python3-pip`
`sudo pip3 install -r requirements.txt`

sudo since we are installing it at the root

Install all missing requirements by hand. This can be checked via the log files, which are set up by nginx and supervisor.
If your Flask application is regularly run inside a virtual environment, start up the virtual environment with the command source venv/bin/activate. Otherwise, it’s time to run your app as you usually would inside your local machine.




