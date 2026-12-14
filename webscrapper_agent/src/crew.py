from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task
import agentstack

@CrewBase
class WebscrapperagentCrew():
    """webscrapper_agent crew"""

    agents_config: dict[str, dict[str, str]]
    tasks_config: dict[str, dict[str, str]]

    @agent
    def scrapper(self) -> Agent:
        config = self.agents_config['scrapper']
        return Agent(
            role=config['role'],
            goal=config['goal'],
            backstory=config['backstory'],
            llm=config['llm'],
            tools=[*agentstack.tools['firecrawl']],  # type: ignore[arg-type]
            verbose=True,
        )

    @agent
    def summarizer(self) -> Agent:
        config = self.agents_config['summarizer']
        return Agent(
            role=config['role'],
            goal=config['goal'],
            backstory=config['backstory'],
            llm=config['llm'],
            tools=[*agentstack.tools['firecrawl']],  # type: ignore[arg-type]
            verbose=True,
        )

    @task
    def summariser(self) -> Task:
        return Task(  # type: ignore[call-arg]
            config=self.tasks_config['summariser'],
        )

    @task
    def scrapping(self) -> Task:
        return Task(  # type: ignore[call-arg]
            config=self.tasks_config['scrapping'],
        )

    @crew
    def crew(self) -> Crew:
        """Creates the Test crew"""
        return Crew(
            agents=self.agents, # type: ignore[attr-defined] # Automatically created by the @agent decorator
            tasks=self.tasks, # type: ignore[attr-defined] # Automatically created by the @task decorator
            process=Process.sequential,
            
            verbose=True,
        )