import kivy
from kivy.app import App
from kivy.uix.label import Label
from kivy.uix.gridlayout import GridLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.widget import Widget
from kivy.properties import ObjectProperty
from kivy.lang import Builder
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.factory import Factory
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import requests

def query(q):
    api_url = 'https://lugf6b98y1.execute-api.us-east-1.amazonaws.com/dev/resource2?requests='+q
    response = requests.get(api_url)
    data = response.json()
    df = pd.DataFrame(data['ans'])
    return df

def get_all_player_name():
    q = "SELECT distinct PLAYER_NAME FROM players"
    return query(q)

def get_player_details(name):
    the_name = "'" + name + "'"
    df_temp = pd.DataFrame()
    column_list = ['GAME_ID', 'TEAM_ID',
       'START_POSITION', 'MIN', 'FGM',
       'FGA', 'FG_PCT', 'FG3M', 'FG3A', 'FG3_PCT', 'FTM', 'FTA', 'FT_PCT',
       'OREB', 'DREB', 'REB', 'AST', 'STL', 'BLK', 'PF', 'PTS',
       'PLUS_MINUS']
    for i in column_list:
      q = "SELECT {} FROM players, games_details WHERE players.PLAYER_NAME = {} and players.PLAYER_ID = games_details.PLAYER_ID".format(i, the_name)
      temp = query(q)
      temp.rename(columns={0: i}, inplace=True)
      df_temp = pd.concat([df_temp, temp], axis=1)
    return df_temp

def get_player_details_features_avg(name, feature):
   the_name = "'" + name + "'"
   q = "SELECT {} FROM players, games_details WHERE players.PLAYER_NAME = {} and players.PLAYER_ID = games_details.PLAYER_ID".format(feature, the_name)
   return np.mean(query(q))[0]

def get_player_details_features_max(name, feature):
   the_name = "'" + name + "'"
   q = "SELECT {} FROM players, games_details WHERE players.PLAYER_NAME = {} and players.PLAYER_ID = games_details.PLAYER_ID".format(feature, the_name)
   return np.max(query(q))[0]

def get_player_triple(name):
   the_name = "'" + name + "'"
   q = "SELECT COUNT(*) FROM players, games_details WHERE players.PLAYER_NAME = {} and players.PLAYER_ID = games_details.PLAYER_ID and PTS >= 10 and REB >= 10 and AST >= 10".format(the_name)
   return query(q)[0][0]

def get_team_avg(team_name, feature, date):
    the_team_name = "'" + team_name + "'"
    the_date = "'" + date + "'"
    q = "SELECT {} FROM ranking WHERE TEAM = {} and STANDINGSDATE = {}".format(feature, the_team_name, the_date)
    temp = query(q)
    return temp[0][0]

def get_games():
    q = "SELECT * FROM games"
    df_temp = pd.DataFrame()
    column_list = ['GAME_DATE_EST', 'GAME_ID', 'HOME_TEAM_ID',
       'VISITOR_TEAM_ID', 'SEASON', 'PTS_home', 'FG_PCT_home',
       'FT_PCT_home', 'FG3_PCT_home', 'AST_home', 'REB_home',
       'PTS_away', 'FG_PCT_away', 'FT_PCT_away', 'FG3_PCT_away', 'AST_away',
       'REB_away', 'HOME_TEAM_WINS']
    for i in column_list:
      q = "SELECT {} FROM games".format(i)
      temp = query(q)
      temp.rename(columns={0: i}, inplace=True)
      df_temp = pd.concat([df_temp, temp], axis=1)
    return df_temp

def get_team(Team_ID):
    df_temp = pd.DataFrame()
    column_list = ['TEAM_ID', 'MIN_YEAR', 'MAX_YEAR', 'ABBREVIATION',
       'NICKNAME', 'CITY', 'ARENA', 'ARENACAPACITY', 'OWNER',
       'GENERALMANAGER', 'HEADCOACH', 'DLEAGUEAFFILIATION']
    for i in column_list:
      q = "SELECT {} FROM teams WHERE TEAM_ID = {}".format(i, Team_ID)
      temp = query(q)
      temp.rename(columns={0: i}, inplace=True)
      df_temp = pd.concat([df_temp, temp], axis=1)
    return df_temp

def get_team_raking(Team_ID):
    df_temp = pd.DataFrame()
    column_list = ['TEAM_ID', 'SEASON_ID', 'STANDINGSDATE', 'CONFERENCE',
       'TEAM', 'G', 'W', 'L', 'W_PCT', 'HOME_RECORD', 'ROAD_RECORD',
       ]
    for i in column_list:
      q = "SELECT {} FROM ranking WHERE TEAM_ID = {}".format(i, Team_ID)
      temp = query(q)
      temp.rename(columns={0: i}, inplace=True)
      df_temp = pd.concat([df_temp, temp], axis=1)
    return df_temp

def get_player():
    df_temp = pd.DataFrame()
    column_list = ['PLAYER_ID', 'PLAYER_NAME']
    for i in column_list:
      q = "SELECT {} FROM players".format(i)
      temp = query(q)
      temp.rename(columns={0: i}, inplace=True)
      df_temp = pd.concat([df_temp, temp], axis=1)
    return df_temp

def get_player_team_association():
    df_temp = pd.DataFrame()
    column_list = ['TEAM_ID', 'PLAYER_ID', 'SEASON']
    for i in column_list:
      q = "SELECT {} FROM player_team_association".format(i)
      temp = query(q)
      temp.rename(columns={0: i}, inplace=True)
      df_temp = pd.concat([df_temp, temp], axis=1)
    return df_temp

class Player_plot():
   
    def __init__(self, name):
       self.name = name
       self.seasonal_stats = self.plot_player_processed_data(self.name)

    def plot_player_processed_data(self, name):
        Stephen_Curry = get_player_details(name)
        games_date = get_games()[["GAME_DATE_EST", "GAME_ID", "SEASON"]]
        stats = Stephen_Curry.merge(games_date, on="GAME_ID", how="left")
        seasonal_stats = stats.groupby("SEASON").sum()/stats.groupby("SEASON").count()
        return seasonal_stats


    def plot_player_point_per_game_average(self):
        #seasonal_stats = plot_player_processed_data(name)
        fig, axes = plt.subplots(1,2, figsize=(15,5))
        fig.suptitle("{}'s Points per Game Averages".format(self.name), fontsize=20)
        sns.barplot(x=self.seasonal_stats["PTS"], y = self.seasonal_stats.index.map(str), ax=axes[0])
        sns.lineplot(y=self.seasonal_stats["PTS"], x = self.seasonal_stats.index.map(str), ax=axes[1])
        axes[1].tick_params(axis='x', labelrotation=45)
        plt.show()

    def plot_player_3PT_attempt(self):
        #seasonal_stats = plot_player_processed_data(name)
        fig, axes = plt.subplots(1,2, figsize=(15,5))
        fig.suptitle("{}'s 3-PT Attempts per Season Averages".format(self.name), fontsize=20)
        sns.barplot(x=self.seasonal_stats["FG3A"], y = self.seasonal_stats.index.map(str), ax=axes[0])
        sns.lineplot(y=self.seasonal_stats["FG3A"], x = self.seasonal_stats.index.map(str), ax=axes[1])
        axes[1].tick_params(axis='x', labelrotation=45)
        plt.show()

    def plot_player_field_goal_percentage(self):
        #seasonal_stats = plot_player_processed_data(name)
        fig, axes = plt.subplots(1,2, figsize=(15,5))
        fig.suptitle("{}'s Field Goal Percentages per Season Averages".format(self.name), fontsize=20)
        sns.barplot(x=self.seasonal_stats["FG_PCT"], y = self.seasonal_stats.index.map(str), ax=axes[0])
        sns.lineplot(y=self.seasonal_stats["FG_PCT"], x = self.seasonal_stats.index.map(str), ax=axes[1])
        axes[1].tick_params(axis='x', labelrotation=45)
        plt.show()

    def plot_player_3PT_percentage(self):
        #seasonal_stats = plot_player_processed_data(name)
        fig, axes = plt.subplots(1,2, figsize=(15,5))
        fig.suptitle("{}'s 3-PT Percentages per Season Averages".format(self.name), fontsize=20)
        sns.barplot(x=self.seasonal_stats["FG3_PCT"], y = self.seasonal_stats.index.map(str), ax=axes[0])
        sns.lineplot(y=self.seasonal_stats["FG3_PCT"], x = self.seasonal_stats.index.map(str), ax=axes[1])
        axes[1].tick_params(axis='x', labelrotation=45)
        plt.show()

class FirstWindow(Screen):
    pass

class SecondWindow(Screen):
    pass

class ThirdWindow(Screen):
    def print_analysis(self):
        name = self.ids.player_input.text
        print(name)
        #self.ids.player_name.text = name
        #print(get_player_details_features_avg(name, "FGM"))
        self.ids.player_FGM.text = str(round(get_player_details_features_avg(name, "FGM"), 3))
        self.ids.player_FGPCT.text = str(round(get_player_details_features_avg(name, "FG_PCT"), 3))
        self.ids.player_FG3M.text = str(round(get_player_details_features_avg(name, "FG3M"), 3))
        self.ids.player_FG3A.text = str(round(get_player_details_features_avg(name, "FG3A"), 3))
        self.ids.player_FG3_PCT.text = str(round(get_player_details_features_avg(name, "FG3_PCT"), 3))
        self.ids.player_FTM.text = str(round(get_player_details_features_avg(name, "FTM"), 3))
        self.ids.player_FTA.text = str(round(get_player_details_features_avg(name, "FTA"), 3))
        self.ids.player_FT_PCT.text = str(round(get_player_details_features_avg(name, "FT_PCT"), 3))
        self.ids.player_OREB.text = str(round(get_player_details_features_avg(name, "OREB"), 3))
        self.ids.player_DREB.text = str(round(get_player_details_features_avg(name, "DREB"), 3))
        self.ids.player_REB.text = str(round(get_player_details_features_avg(name, "REB"), 3))
        self.ids.player_AST.text = str(round(get_player_details_features_avg(name, "AST"), 3))
        self.ids.player_STL.text = str(round(get_player_details_features_avg(name, "STL"), 3))
        self.ids.player_BLK.text = str(round(get_player_details_features_avg(name, "BLK"), 3))
        self.ids.player_PF.text = str(round(get_player_details_features_avg(name, "PF"), 3))
        self.ids.player_PTS.text = str(round(get_player_details_features_avg(name, "PTS"), 3))
        self.ids.player_REB_max.text = str(get_player_details_features_max(name, "REB"))
        self.ids.player_AST_max.text = str(get_player_details_features_max(name, "AST"))
        self.ids.player_PTS_max.text = str(get_player_details_features_max(name, "PTS"))
        self.ids.player_triple.text = str(get_player_triple(name))
        


class ForthWindow(Screen):
    def processed_analysis(self):
        name = self.ids.player_input.text
        #self.ids.player_name.text = name
        self.A = Player_plot(name)
        self.ids.processed_check.text = "OK, You Can Draw Graph Now!"

    def draw1(self):
        self.A.plot_player_point_per_game_average()

    def draw2(self):
        self.A.plot_player_3PT_attempt()

    def draw3(self):
        self.A.plot_player_field_goal_percentage()

    def draw4(self):
        self.A.plot_player_3PT_percentage()

    def back_text_restart(self):
        self.ids.processed_check.text = "You Should Submit Name First Then Draw Graph!\n\n              Please Wait For A Few Minutes"


class FifthWindow(Screen):
    def print_analysis(self):
        name = self.ids.player_input.text
        self.ids.team_name.text = name
        date = self.ids.player_input_date.text
        self.ids.season.text = str(get_team_avg(name, "SEASON_ID", date))
        self.ids.team_G.text = str(get_team_avg(name, "G", date))
        self.ids.team_W.text = str(get_team_avg(name, "W", date))
        self.ids.team_L.text = str(get_team_avg(name, "L", date))
        self.ids.team_W_PCT.text = str(get_team_avg(name, "W_PCT", date))
        self.ids.team_HOME_RECORD.text = str(get_team_avg(name, "HOME_RECORD", date))
        self.ids.team_ROAD_RECORD.text = str(get_team_avg(name, "ROAD_RECORD", date))

class WindowManager(ScreenManager):
    pass


kv = Builder.load_file("db_final_app.kv")

class MyeApp(App):

    def build(self):
        return kv

if __name__ == '__main__':
    MyeApp().run()

#Stephen Curry
#Memphis