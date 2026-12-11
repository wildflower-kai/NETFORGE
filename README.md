\# NETFORGE

\### Network Traffic Analysis \& Congestion-Aware Routing



NETFORGE is a Python-based network simulation and analysis application built with Streamlit. It demonstrates how network conditions such as congestion, node failures, and link failures can affect routing decisions and network availability.



\## Features



\- \*\*Network Generation:\*\* Generate configurable network topologies.

\- \*\*Network Visualization:\*\* Explore network nodes, connections, and selected routes.

\- \*\*Routing Algorithms:\*\* Calculate routes using latency, bandwidth, and balanced cost strategies.

\- \*\*Congestion Simulation:\*\* Modify link congestion and observe its effect on routing.

\- \*\*Failure Simulation:\*\* Simulate node and link failures and restore network components.

\- \*\*Automatic Rerouting:\*\* Find alternative routes when the current route becomes unavailable.

\- \*\*Resilience Analysis:\*\* Evaluate whether alternative paths are available after link failures.

\- \*\*Network Monitoring:\*\* View network health metrics and simulation activity logs.



\## Technology Stack



\- Python

\- Streamlit

\- NetworkX

\- Plotly

\- Pandas

\- NumPy

\- Pytest



\## Project Structure



```text

NETFORGE/

├── app.py

├── requirements.txt

├── README.md

├── .gitignore

├── engine/

│   ├── network.py

│   ├── routing.py

│   └── simulation.py

├── components/

├── tests/

│   ├── test\_network.py

│   ├── test\_routing.py

│   └── test\_simulation.py

└── assets/

```



\## Installation



\### 1. Clone the repository



```bash

git clone https://github.com/YOUR\_USERNAME/NETFORGE.git

cd NETFORGE

```



\### 2. Create a virtual environment



```bash

python -m venv .venv

```



\### 3. Activate the environment



Windows PowerShell:



```powershell

.\\.venv\\Scripts\\Activate.ps1

```



\### 4. Install dependencies



```bash

pip install -r requirements.txt

```



\### 5. Run NETFORGE



```bash

streamlit run app.py

```



\## Testing



Run the automated test suite using:



```bash

python -m pytest -q

```



The project currently passes \*\*29 automated tests\*\*.



\## How It Works



NETFORGE represents a computer network as a graph. Nodes represent network devices, while edges represent connections with attributes such as latency, bandwidth, congestion, and availability.



The routing engine calculates link costs according to the selected routing strategy and uses Dijkstra's shortest-path algorithm to determine a route.



Users can simulate changing network conditions, including congestion and component failures, to observe their effects on route selection and network resilience.



\## Project Scope



NETFORGE is an educational network simulation and analysis project. It models network conditions and routing behavior; it does not capture or analyze live network packets.



\## Author



\*\*Anoop S B\*\*



StreamLit : https://netforge.streamlit.app/



\---



\*Built as a project exploring computer networks, graph algorithms, routing strategies, and network resilience.\*

